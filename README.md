# Divya S — Freelance AI Studio & Client Command Dashboard

A full-stack FastAPI + SQLite portfolio, client intake website, Gmail inbox checker, and beginner freelance playbook tailored to **Divya S** (`AI Developer | LLM Applications, FastAPI & AI Automation`).

## Features
- **Public Portfolio & Client Intake (`/`)**: Showcases services, projects, experience, technical skills, and a project inquiry form (`POST /api/leads`).
- **Password-Protected Freelancer Dashboard (`/dashboard`)**:
  - **Client Leads & Pipeline**: Track leads (`New` → `Replied` → `Call Booked` → `Proposal Sent` → `Won`), view Resume Fit Score %, and generate copy-ready Discovery Replies & 1-Page Proposals.
  - **Gmail Inbox Checker**: Syncs `sdivya1597@gmail.com` via Gmail IMAP App Password (or Gmail CLI locally) and imports client emails into your pipeline.
  - **Beginner Client Playbook & Pricing Calculator**: Step-by-step guidance on handling your first clients and splitting milestone payments safely.
  - **Email Alert Settings**: Instant Gmail notifications via SMTP App Password whenever a client submits the website form.

## Run Locally
```powershell
cd C:\Users\Lenovo\.gemini\antigravity\scratch\divya-freelance-studio
python -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```
Open:
- Portfolio: `http://127.0.0.1:8000/`
- Dashboard: `http://127.0.0.1:8000/dashboard`

## Deploy to a Public URL (Render Free Tier)
1. Push this repository to GitHub (`github.com/sdivya1597-beep/divya-freelance-studio`).
2. In [Render](https://render.com), click **New + → Web Service** (or **New + → Blueprint** using `render.yaml`) and connect your repo.
3. Set these Environment Variables in Render:
   - `DASHBOARD_PASSWORD`: your private password to unlock `/dashboard`
   - `SMTP_APP_PASSWORD`: your 16-character Gmail App Password (so client inquiries also email `sdivya1597@gmail.com`)
   - `EMAIL_ALERTS_ENABLED`: `1`
4. Deploy to receive your live public `https://...onrender.com` URL!
