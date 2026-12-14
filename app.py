"""FastAPI backend for Divya S — Freelance AI Studio & Client Command Dashboard."""

from __future__ import annotations

import email as py_email
import hashlib
import hmac
import imaplib
import os
import re
import shutil
import smtplib
import subprocess
import time
from email.header import decode_header
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

import db
from resume_data import BUDGET_OPTIONS, PLAYBOOK_STEPS, PROFILE, PROJECTS, SERVICES

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
COOKIE_NAME = "divya_dash_session"

app = FastAPI(title="Divya S — Freelance AI Studio", version="1.1.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.on_event("startup")
def on_startup() -> None:
    db.init_db()


class LeadCreate(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=120)
    client_email: str = Field(..., min_length=5, max_length=160)
    company: str = Field(default="", max_length=120)
    phone_or_whatsapp: str = Field(default="", max_length=60)
    service_id: str = Field(..., min_length=2, max_length=80)
    budget: str = Field(..., min_length=2, max_length=100)
    timeline: str = Field(..., min_length=2, max_length=80)
    preferred_contact: str = Field(default="Email", max_length=40)
    project_brief: str = Field(..., min_length=10, max_length=3000)

    @field_validator("client_email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        val = v.strip()
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", val):
            raise ValueError("Please enter a valid email address.")
        return val


class LeadUpdate(BaseModel):
    status: str | None = None
    notes: str | None = None


class SettingsUpdate(BaseModel):
    owner_email: str | None = None
    smtp_host: str | None = None
    smtp_port: str | None = None
    smtp_user: str | None = None
    smtp_app_password: str | None = None
    email_alerts_enabled: str | None = None


class ChecklistToggle(BaseModel):
    item_id: str
    completed: bool


class ImportEmailLead(BaseModel):
    sender: str
    subject: str
    snippet: str = ""


class AuthPasswordPayload(BaseModel):
    password: str = Field(..., min_length=4, max_length=128)


def _session_secret() -> str:
    env_secret = os.environ.get("SESSION_SECRET", "").strip()
    if env_secret:
        return env_secret
    return db.get_setting("session_secret") or "fallback-session-secret"


def _make_session_token() -> str:
    ts = str(int(time.time()))
    sig = hmac.new(_session_secret().encode("utf-8"), ts.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{ts}.{sig}"


def _verify_session_token(token: str | None) -> bool:
    if not token or "." not in token:
        return False
    ts, sig = token.split(".", 1)
    if not ts.isdigit():
        return False
    # Expire after 7 days
    if int(time.time()) - int(ts) > 7 * 86400:
        return False
    expected = hmac.new(_session_secret().encode("utf-8"), ts.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(sig, expected)


def _auth_mode() -> tuple[bool, bool]:
    """Return (is_configured, uses_env_password)."""
    env_pw = os.environ.get("DASHBOARD_PASSWORD", "").strip()
    if env_pw:
        return True, True
    stored_hash = db.get_setting("admin_password_hash").strip()
    return bool(stored_hash), False


def require_dashboard_auth(request: Request) -> None:
    is_configured, _ = _auth_mode()
    if not is_configured:
        raise HTTPException(status_code=401, detail="Dashboard password setup required.")
    token = request.cookies.get(COOKIE_NAME)
    if not _verify_session_token(token):
        raise HTTPException(status_code=401, detail="Please sign in to access the dashboard.")


def _set_session_cookie(resp: JSONResponse, request: Request) -> None:
    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    resp.set_cookie(
        key=COOKIE_NAME,
        value=_make_session_token(),
        httponly=True,
        samesite="lax",
        secure=is_https,
        max_age=7 * 86400,
    )


def _send_smtp_alert(lead: dict[str, Any]) -> tuple[bool, str]:
    settings = db.get_settings()
    if settings.get("email_alerts_enabled") != "1":
        return False, "SMTP alerts disabled"
    app_pw = settings.get("smtp_app_password", "").strip()
    if not app_pw:
        return False, "No Gmail App Password configured"

    smtp_host = settings.get("smtp_host", "smtp.gmail.com")
    smtp_port = int(settings.get("smtp_port", "587") or 587)
    smtp_user = settings.get("smtp_user", PROFILE["email"])
    owner_email = settings.get("owner_email", PROFILE["email"])

    msg = EmailMessage()
    msg["Subject"] = f"New Freelance Client Lead: {lead['client_name']} ({lead['service_title']})"
    msg["From"] = smtp_user
    msg["To"] = owner_email
    msg.set_content(
        f"Hi Divya,\n\n"
        f"You received a new client inquiry on your Freelance AI Studio website!\n\n"
        f"Client Name: {lead['client_name']}\n"
        f"Email: {lead['client_email']}\n"
        f"Company: {lead['company'] or 'N/A'}\n"
        f"Phone/WhatsApp: {lead['phone_or_whatsapp'] or 'N/A'}\n"
        f"Service: {lead['service_title']}\n"
        f"Budget: {lead['budget']}\n"
        f"Timeline: {lead['timeline']}\n"
        f"Preferred Contact: {lead['preferred_contact']}\n"
        f"Resume Fit Score: {lead['fit_score']}%\n\n"
        f"Project Brief:\n{lead['project_brief']}\n\n"
        f"Open your Dashboard (/dashboard) to reply with a ready-made proposal template.\n"
    )
    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(smtp_user, app_pw)
            server.send_message(msg)
        return True, "Alert sent"
    except Exception as exc:
        return False, str(exc)


def _parse_gmail_cli_output(raw: str) -> list[dict[str, str]]:
    blocks = re.split(r"--- Message \d+ ---\s*", raw)
    messages: list[dict[str, str]] = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        header_part, _, body_part = block.partition("\n---\n")
        if not body_part:
            header_part, _, body_part = block.partition("\r\n---\r\n")
        headers: dict[str, str] = {}
        for line in header_part.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()
        clean_body = re.sub(r"\s+", " ", body_part).strip()
        messages.append(
            {
                "date": headers.get("date", ""),
                "subject": headers.get("subject", "(No Subject)"),
                "from": headers.get("from", "Unknown Sender"),
                "snippet": clean_body[:240] + ("..." if len(clean_body) > 240 else ""),
            }
        )
    return messages


def _decode_mime_header(val: str | None) -> str:
    if not val:
        return ""
    parts = decode_header(val)
    out = []
    for text, enc in parts:
        if isinstance(text, bytes):
            out.append(text.decode(enc or "utf-8", errors="replace"))
        else:
            out.append(text)
    return "".join(out)


def _check_imap_inbox(smtp_user: str, app_pw: str, limit: int = 8) -> list[dict[str, str]]:
    mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    try:
        mail.login(smtp_user, app_pw)
        mail.select("INBOX")
        _, data = mail.search(None, "ALL")
        ids = data[0].split()
        recent_ids = list(reversed(ids[-limit:]))
        messages: list[dict[str, str]] = []
        for msg_id in recent_ids:
            _, msg_data = mail.fetch(msg_id, "(RFC822.HEADER)")
            raw_hdr = msg_data[0][1] if msg_data and isinstance(msg_data[0], tuple) else b""
            parsed = py_email.message_from_bytes(raw_hdr)
            messages.append(
                {
                    "date": parsed.get("Date", ""),
                    "subject": _decode_mime_header(parsed.get("Subject")) or "(No Subject)",
                    "from": _decode_mime_header(parsed.get("From")) or "Unknown Sender",
                    "snippet": "Fetched via Gmail IMAP (click Import as Client Lead to save into pipeline).",
                }
            )
        return messages
    finally:
        try:
            mail.logout()
        except Exception:
            pass


# ---- Public Routes ----

@app.get("/")
def serve_portfolio() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/dashboard")
def serve_dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "dashboard.html")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/profile")
def get_profile() -> dict[str, Any]:
    return {
        "profile": PROFILE,
        "services": SERVICES,
        "projects": PROJECTS,
        "budget_options": BUDGET_OPTIONS,
    }


@app.post("/api/leads", status_code=201)
def submit_lead(payload: LeadCreate) -> dict[str, Any]:
    lead = db.create_lead(payload.model_dump())
    sent, alert_note = _send_smtp_alert(lead)
    if sent:
        lead = db.update_lead(lead["id"], email_notified=1) or lead
    return {
        "lead": {
            "id": lead["id"],
            "client_name": lead["client_name"],
            "service_title": lead["service_title"],
        },
        "email_alert_sent": sent,
        "email_alert_note": alert_note,
        "message": "Thank you! Your project inquiry has been received by Divya S.",
    }


# ---- Dashboard Auth Routes ----

@app.get("/api/auth/status")
def auth_status(request: Request) -> dict[str, Any]:
    is_configured, uses_env = _auth_mode()
    authenticated = is_configured and _verify_session_token(request.cookies.get(COOKIE_NAME))
    return {
        "needs_setup": not is_configured,
        "authenticated": authenticated,
        "uses_env_password": uses_env,
    }


@app.post("/api/auth/setup")
def auth_setup(payload: AuthPasswordPayload, request: Request) -> JSONResponse:
    is_configured, _ = _auth_mode()
    if is_configured:
        raise HTTPException(status_code=400, detail="Dashboard password is already configured. Please sign in.")
    db.set_setting("admin_password_hash", db.hash_password(payload.password))
    resp = JSONResponse({"authenticated": True})
    _set_session_cookie(resp, request)
    return resp


@app.post("/api/auth/login")
def auth_login(payload: AuthPasswordPayload, request: Request) -> JSONResponse:
    is_configured, uses_env = _auth_mode()
    if not is_configured:
        raise HTTPException(status_code=400, detail="No dashboard password set yet.")
    if uses_env:
        expected = os.environ.get("DASHBOARD_PASSWORD", "").strip()
        valid = hmac.compare_digest(payload.password, expected)
    else:
        valid = db.verify_password(payload.password, db.get_setting("admin_password_hash"))
    if not valid:
        raise HTTPException(status_code=401, detail="Incorrect password.")
    resp = JSONResponse({"authenticated": True})
    _set_session_cookie(resp, request)
    return resp


@app.post("/api/auth/logout")
def auth_logout() -> JSONResponse:
    resp = JSONResponse({"authenticated": False})
    resp.delete_cookie(COOKIE_NAME)
    return resp


# ---- Protected Dashboard Routes ----

@app.get("/api/leads", dependencies=[Depends(require_dashboard_auth)])
def get_leads(status: str | None = Query(default=None)) -> dict[str, Any]:
    all_leads = db.list_leads()
    filtered = db.list_leads(status) if status else all_leads
    stats = {
        "total": len(all_leads),
        "new": sum(1 for l in all_leads if l["status"] == "New"),
        "active": sum(1 for l in all_leads if l["status"] in {"Replied", "Call Booked", "Proposal Sent"}),
        "won": sum(1 for l in all_leads if l["status"] == "Won"),
    }
    return {"leads": filtered, "stats": stats, "statuses": db.VALID_STATUSES}


@app.patch("/api/leads/{lead_id}", dependencies=[Depends(require_dashboard_auth)])
def patch_lead(lead_id: int, payload: LeadUpdate) -> dict[str, Any]:
    if payload.status and payload.status not in db.VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status value.")
    updated = db.update_lead(lead_id, status=payload.status, notes=payload.notes)
    if not updated:
        raise HTTPException(status_code=404, detail="Lead not found.")
    return {"lead": updated}


@app.delete("/api/leads/{lead_id}", dependencies=[Depends(require_dashboard_auth)])
def remove_lead(lead_id: int) -> dict[str, bool]:
    ok = db.delete_lead(lead_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Lead not found.")
    return {"deleted": True}


@app.get("/api/leads/{lead_id}/reply-template", dependencies=[Depends(require_dashboard_auth)])
def get_reply_template(lead_id: int) -> dict[str, Any]:
    lead = db.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")

    service = next((s for s in SERVICES if s["id"] == lead["service_id"]), SERVICES[0])
    first_name = lead["client_name"].split()[0]

    discovery_subject = f"Re: {lead['service_title']} — Next Steps ({PROFILE['name']})"
    discovery_reply = (
        f"Hi {first_name},\n\n"
        f"Thank you for reaching out regarding {lead['service_title']}!\n"
        f"I reviewed your project brief and this aligns very closely with my recent work in "
        f"{', '.join(lead['matched_skills'][:4]) or ', '.join(service['tech'][:3])}.\n\n"
        f"To make sure I give you an accurate timeline and quote (keeping your {lead['budget']} target in mind), "
        f"could you share a few quick details?\n"
        f"1. What sample inputs/data do you currently have (PDFs, Excel/JSON, website URLs, APIs)?\n"
        f"2. What is the ideal final output or user flow your team expects?\n"
        f"3. Would you be open to a quick 15-minute discovery call this week?\n\n"
        f"I am available on {lead['preferred_contact']} or via Google Meet—let me know what time works best for you.\n\n"
        f"Best regards,\n"
        f"{PROFILE['name']}\n"
        f"{PROFILE['headline']}\n"
        f"{PROFILE['email']} | {PROFILE['phone']}\n"
        f"GitHub: {PROFILE['github']}"
    )

    deliverables_text = "\n".join(f"- {d}" for d in service["deliverables"])
    proposal_text = (
        f"PROJECT PROPOSAL — {lead['service_title'].upper()}\n"
        f"Prepared for: {lead['client_name']}" + (f" ({lead['company']})" if lead["company"] else "") + "\n"
        f"Prepared by: {PROFILE['name']} ({PROFILE['email']})\n\n"
        f"1. PROJECT GOAL\n"
        f"{lead['project_brief']}\n\n"
        f"2. PROPOSED DELIVERABLES\n"
        f"{deliverables_text}\n\n"
        f"3. TECH STACK\n"
        f"{', '.join(service['tech'])}\n\n"
        f"4. ESTIMATED TIMELINE & INVESTMENT\n"
        f"- Timeline: {lead['timeline']} (Typical turnaround: {service['turnaround']})\n"
        f"- Estimated Budget Tier: {lead['budget']} (Starting from {service['starting_price_inr']} / {service['starting_price_usd']})\n"
        f"- Payment Milestones: 40% Advance to kick off | 30% Mid-project working demo | 30% Final code & handover\n\n"
        f"5. INCLUDES\n"
        f"- Clean, documented Python/Web source code via GitHub or ZIP\n"
        f"- Setup README + short walkthrough video\n"
        f"- 7 days of post-delivery bug-fix support\n"
    )

    return {
        "subject": discovery_subject,
        "discovery_reply": discovery_reply,
        "proposal_text": proposal_text,
    }


@app.get("/api/mail/check", dependencies=[Depends(require_dashboard_auth)])
def check_mail(query: str = Query(default="in:inbox"), max_results: int = Query(default=8, ge=1, le=20)) -> dict[str, Any]:
    """Check Divya's Gmail inbox via Antigravity Gmail CLI or configured Gmail IMAP App Password."""
    gmail_bin = shutil.which("gmail")
    if gmail_bin:
        try:
            proc = subprocess.run(
                [gmail_bin, "readonly", "read", query, "--max", str(max_results)],
                capture_output=True,
                text=True,
                timeout=15,
                encoding="utf-8",
                errors="replace",
            )
            if proc.returncode == 0 and proc.stdout.strip():
                messages = _parse_gmail_cli_output(proc.stdout)
                return {
                    "connected": True,
                    "source": "gmail_cli",
                    "account": PROFILE["email"],
                    "messages": messages,
                    "note": "Live Gmail inbox synced via connected Gmail CLI.",
                }
        except Exception:
            pass

    settings = db.get_settings()
    app_pw = settings.get("smtp_app_password", "").strip()
    smtp_user = settings.get("smtp_user", PROFILE["email"]).strip() or PROFILE["email"]
    if app_pw:
        try:
            messages = _check_imap_inbox(smtp_user, app_pw, limit=max_results)
            return {
                "connected": True,
                "source": "gmail_imap",
                "account": smtp_user,
                "messages": messages,
                "note": "Live Gmail inbox synced via Gmail IMAP App Password.",
            }
        except Exception as exc:
            return {
                "connected": False,
                "source": "imap_error",
                "account": smtp_user,
                "messages": [],
                "note": f"IMAP check failed: {exc}. Verify your 16-character Gmail App Password in Settings.",
            }

    return {
        "connected": False,
        "source": "unconfigured",
        "account": PROFILE["email"],
        "messages": [],
        "note": (
            "Gmail IMAP sync is not configured yet. Add a Gmail App Password in the Settings tab "
            "(or SMTP_APP_PASSWORD in Render Environment Variables) to sync Gmail and send alerts."
        ),
    }


@app.post("/api/mail/import-lead", status_code=201, dependencies=[Depends(require_dashboard_auth)])
def import_email_as_lead(payload: ImportEmailLead) -> dict[str, Any]:
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", payload.sender)
    sender_email = email_match.group(0) if email_match else "client@example.com"
    sender_name = re.sub(r"<[^>]+>", "", payload.sender).strip() or sender_email.split("@")[0]

    lead = db.create_lead(
        {
            "client_name": sender_name,
            "client_email": sender_email,
            "company": "Imported from Gmail",
            "phone_or_whatsapp": "",
            "service_id": SERVICES[0]["id"],
            "budget": "Not sure yet — need guidance",
            "timeline": "Flexible",
            "preferred_contact": "Email",
            "project_brief": f"Email Subject: {payload.subject}\n\n{payload.snippet}",
        }
    )
    return {"lead": lead}


@app.get("/api/settings", dependencies=[Depends(require_dashboard_auth)])
def read_settings() -> dict[str, Any]:
    raw = db.get_settings()
    safe = {
        "owner_email": raw.get("owner_email", PROFILE["email"]),
        "smtp_host": raw.get("smtp_host", "smtp.gmail.com"),
        "smtp_port": raw.get("smtp_port", "587"),
        "smtp_user": raw.get("smtp_user", PROFILE["email"]),
        "email_alerts_enabled": raw.get("email_alerts_enabled", "0"),
        "has_app_password": bool(raw.get("smtp_app_password", "").strip()),
        "smtp_app_password": "",
    }
    return {"settings": safe}


@app.post("/api/settings", dependencies=[Depends(require_dashboard_auth)])
def save_settings(payload: SettingsUpdate) -> dict[str, Any]:
    updates: dict[str, str] = {}
    for k, v in payload.model_dump(exclude_none=True).items():
        if k == "smtp_app_password" and v == "":
            continue
        updates[k] = v
    saved = db.update_settings(updates)
    safe = {
        "owner_email": saved.get("owner_email", PROFILE["email"]),
        "smtp_host": saved.get("smtp_host", "smtp.gmail.com"),
        "smtp_port": saved.get("smtp_port", "587"),
        "smtp_user": saved.get("smtp_user", PROFILE["email"]),
        "email_alerts_enabled": saved.get("email_alerts_enabled", "0"),
        "has_app_password": bool(saved.get("smtp_app_password", "").strip()),
        "smtp_app_password": "",
    }
    return {"settings": safe, "saved": True}


@app.get("/api/playbook", dependencies=[Depends(require_dashboard_auth)])
def get_playbook() -> dict[str, Any]:
    return {
        "steps": PLAYBOOK_STEPS,
        "checklist": db.get_checklist(),
        "services": SERVICES,
    }


@app.post("/api/checklist", dependencies=[Depends(require_dashboard_auth)])
def update_checklist(payload: ChecklistToggle) -> dict[str, Any]:
    items = db.toggle_checklist(payload.item_id, payload.completed)
    return {"checklist": items}
