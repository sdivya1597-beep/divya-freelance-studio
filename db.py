"""SQLite database layer for Divya S Freelance Studio."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from resume_data import LAUNCH_CHECKLIST, PROFILE, SERVICES

DB_PATH = Path(__file__).resolve().parent / "freelance_studio.db"

VALID_STATUSES = [
    "New",
    "Replied",
    "Call Booked",
    "Proposal Sent",
    "Won",
    "Archived",
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt_hex: str | None = None) -> str:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return f"{salt.hex()}:{dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if ":" not in stored_hash:
        return False
    salt_hex, expected_hex = stored_hash.split(":", 1)
    candidate = hash_password(password, salt_hex).split(":", 1)[1]
    return hmac.compare_digest(candidate, expected_hex)


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_name TEXT NOT NULL,
                client_email TEXT NOT NULL,
                company TEXT DEFAULT '',
                phone_or_whatsapp TEXT DEFAULT '',
                service_id TEXT NOT NULL,
                service_title TEXT NOT NULL,
                budget TEXT NOT NULL,
                timeline TEXT NOT NULL,
                preferred_contact TEXT DEFAULT 'Email',
                project_brief TEXT NOT NULL,
                fit_score INTEGER DEFAULT 80,
                matched_skills TEXT DEFAULT '[]',
                status TEXT DEFAULT 'New',
                notes TEXT DEFAULT '',
                email_notified INTEGER DEFAULT 0,
                is_demo INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checklist_state (
                item_id TEXT PRIMARY KEY,
                completed INTEGER DEFAULT 0
            )
            """
        )

        for item in LAUNCH_CHECKLIST:
            conn.execute(
                "INSERT OR IGNORE INTO checklist_state (item_id, completed) VALUES (?, 0)",
                (item["id"],),
            )

        defaults = {
            "owner_email": PROFILE["email"],
            "smtp_host": "smtp.gmail.com",
            "smtp_port": "587",
            "smtp_user": PROFILE["email"],
            "smtp_app_password": "",
            "email_alerts_enabled": "0",
            "session_secret": secrets.token_hex(32),
            "admin_password_hash": "",
        }
        for key, value in defaults.items():
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (key, value),
            )

        count = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        if count == 0:
            now = datetime.now(timezone.utc).isoformat()
            conn.execute(
                """
                INSERT INTO leads (
                    client_name, client_email, company, phone_or_whatsapp,
                    service_id, service_title, budget, timeline, preferred_contact,
                    project_brief, fit_score, matched_skills, status, notes,
                    email_notified, is_demo, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 1, ?, ?)
                """,
                (
                    "Arjun Mehta (Sample Lead)",
                    "arjun.sample@example.com",
                    "FinDocs Advisory",
                    "+91 98765 00000",
                    "local-private-ai",
                    "Private Self-Hosted AI (Ollama)",
                    "₹15,000 – ₹35,000 ($180 – $420)",
                    "1–2 Weeks",
                    "Email",
                    "Sample inquiry: We want a private document Q&A assistant running locally on our office Ubuntu server using Ollama so client PDFs never leave our network.",
                    96,
                    json.dumps(["Ollama", "Open WebUI", "Docker", "FastAPI", "Linux (Ubuntu)"]),
                    "New",
                    "This is a sample lead so you can test replying, updating status, and using the beginner playbook. Archive or delete it anytime.",
                    now,
                    now,
                ),
            )
        conn.commit()


def compute_fit_score(service_id: str, brief: str) -> tuple[int, list[str]]:
    """Estimate how strongly a client inquiry matches Divya's resume skills."""
    keyword_map = {
        "llm": "LLM APIs",
        "claude": "Claude API",
        "gpt": "LLM APIs",
        "ai": "AI Automation",
        "rag": "RAG Pipelines",
        "langchain": "LangChain",
        "pdf": "Document AI",
        "document": "Document AI",
        "resume": "NLP / Resume Parsing",
        "ollama": "Ollama",
        "local": "Self-Hosted LLM",
        "private": "Private AI",
        "docker": "Docker",
        "fastapi": "FastAPI",
        "flask": "Flask",
        "streamlit": "Streamlit",
        "react": "React.js",
        "dashboard": "Dashboards",
        "scrap": "Selenium / BeautifulSoup",
        "selenium": "Selenium",
        "tender": "Tender Automation",
        "ocr": "Tesseract OCR",
        "speech": "Speech Recognition",
        "meeting": "Meeting Summarizer",
        "video": "FFmpeg / Media Automation",
        "ml": "Scikit-learn",
        "predict": "ML Prediction",
        "api": "REST APIs",
    }
    lower_brief = brief.lower()
    matched: list[str] = []
    for kw, label in keyword_map.items():
        if kw in lower_brief and label not in matched:
            matched.append(label)

    service = next((s for s in SERVICES if s["id"] == service_id), None)
    if service:
        for tech in service["tech"]:
            if tech not in matched and len(matched) < 5:
                matched.append(tech)

    score = min(98, 72 + len(matched) * 5)
    return score, matched[:6]


def create_lead(data: dict[str, Any]) -> dict[str, Any]:
    service = next((s for s in SERVICES if s["id"] == data["service_id"]), SERVICES[0])
    score, matched_skills = compute_fit_score(service["id"], data["project_brief"])
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO leads (
                client_name, client_email, company, phone_or_whatsapp,
                service_id, service_title, budget, timeline, preferred_contact,
                project_brief, fit_score, matched_skills, status, notes,
                email_notified, is_demo, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'New', '', 0, 0, ?, ?)
            """,
            (
                data["client_name"].strip(),
                data["client_email"].strip(),
                data.get("company", "").strip(),
                data.get("phone_or_whatsapp", "").strip(),
                service["id"],
                service["title"],
                data["budget"].strip(),
                data["timeline"].strip(),
                data.get("preferred_contact", "Email").strip(),
                data["project_brief"].strip(),
                score,
                json.dumps(matched_skills),
                now,
                now,
            ),
        )
        lead_id = cur.lastrowid
        conn.commit()
    return get_lead(lead_id)  # type: ignore[return-value]


def _row_to_lead(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    try:
        d["matched_skills"] = json.loads(d.get("matched_skills") or "[]")
    except json.JSONDecodeError:
        d["matched_skills"] = []
    d["is_demo"] = bool(d.get("is_demo", 0))
    d["email_notified"] = bool(d.get("email_notified", 0))
    return d


def list_leads(status: str | None = None) -> list[dict[str, Any]]:
    with get_conn() as conn:
        if status and status != "All":
            rows = conn.execute(
                "SELECT * FROM leads WHERE status = ? ORDER BY id DESC",
                (status,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
    return [_row_to_lead(r) for r in rows]


def get_lead(lead_id: int) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    return _row_to_lead(row) if row else None


def update_lead(lead_id: int, status: str | None = None, notes: str | None = None, email_notified: int | None = None) -> dict[str, Any] | None:
    existing = get_lead(lead_id)
    if not existing:
        return None
    new_status = status if status in VALID_STATUSES else existing["status"]
    new_notes = notes if notes is not None else existing["notes"]
    new_notified = email_notified if email_notified is not None else (1 if existing["email_notified"] else 0)
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        conn.execute(
            "UPDATE leads SET status = ?, notes = ?, email_notified = ?, updated_at = ? WHERE id = ?",
            (new_status, new_notes, new_notified, now, lead_id),
        )
        conn.commit()
    return get_lead(lead_id)


def delete_lead(lead_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
        conn.commit()
        return cur.rowcount > 0


def get_settings() -> dict[str, str]:
    with get_conn() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    result = {r["key"]: r["value"] for r in rows}

    # Allow cloud environment variables (Render/Railway) to persist across container restarts
    env_map = {
        "owner_email": "OWNER_EMAIL",
        "smtp_host": "SMTP_HOST",
        "smtp_port": "SMTP_PORT",
        "smtp_user": "SMTP_USER",
        "smtp_app_password": "SMTP_APP_PASSWORD",
        "email_alerts_enabled": "EMAIL_ALERTS_ENABLED",
    }
    for setting_key, env_name in env_map.items():
        env_val = os.environ.get(env_name, "").strip()
        if env_val:
            result[setting_key] = env_val
    return result


def get_setting(key: str) -> str:
    return get_settings().get(key, "")


def set_setting(key: str, value: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        conn.commit()


def update_settings(updates: dict[str, str]) -> dict[str, str]:
    allowed = {
        "owner_email",
        "smtp_host",
        "smtp_port",
        "smtp_user",
        "smtp_app_password",
        "email_alerts_enabled",
    }
    with get_conn() as conn:
        for k, v in updates.items():
            if k in allowed:
                conn.execute(
                    "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (k, str(v)),
                )
        conn.commit()
    return get_settings()


def get_checklist() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT item_id, completed FROM checklist_state").fetchall()
    done_map = {r["item_id"]: bool(r["completed"]) for r in rows}
    return [
        {
            "id": item["id"],
            "label": item["label"],
            "completed": done_map.get(item["id"], False),
        }
        for item in LAUNCH_CHECKLIST
    ]


def toggle_checklist(item_id: str, completed: bool) -> list[dict[str, Any]]:
    with get_conn() as conn:
        conn.execute(
            "UPDATE checklist_state SET completed = ? WHERE item_id = ?",
            (1 if completed else 0, item_id),
        )
        conn.commit()
    return get_checklist()
