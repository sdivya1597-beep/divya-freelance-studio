"""Structured resume data, services, projects, and beginner freelance playbook for Divya S."""

PROFILE = {
    "name": "Divya S",
    "headline": "AI Developer | LLM Applications, FastAPI & AI Automation",
    "location": "Trichy, India",
    "email": "sdivya1597@gmail.com",
    "phone": "+91 9894496345",
    "linkedin": "https://www.linkedin.com/in/divya-divya",
    "github": "https://github.com/sdivya1597-beep",
    "topmate": "https://topmate.io/divya_s53",
    "availability": "Available for Freelance AI & Automation Projects",
    "summary": (
        "AI/ML Engineer with hands-on industry internship experience building and deploying "
        "AI-powered applications using Python, FastAPI, Flask, Streamlit, and LLM APIs "
        "(Claude, Hugging Face). Experienced in REST API integration, multi-pipeline automation, "
        "web scraping, React dashboards, and private local LLM deployments with Ollama."
    ),
    "experience": [
        {
            "role": "AI/ML Intern — AI & Automation Department",
            "company": "AI & Automation Engineering Firm",
            "location": "Tiruchirappalli, India",
            "period": "Apr 2026 – Present",
            "highlights": [
                "Design and build AI/ML-powered tools and automation systems for engineering workflows from prototype to internal server deployment.",
                "Develop FastAPI and Flask backend services integrating Claude and Hugging Face LLM APIs for text generation, summarization, and content automation.",
                "Build interactive Streamlit and React frontends so non-technical teams can use AI tools effortlessly.",
            ],
        }
    ],
    "education": {
        "degree": "Diploma in Computer Engineering",
        "institution": "Periyar Centenary Polytechnic College, Thanjavur, India",
        "coursework": [
            "Artificial Intelligence",
            "Machine Learning",
            "Deep Learning",
            "NLP",
            "Time Series Analysis",
            "Data Science",
        ],
    },
    "skill_groups": [
        {
            "category": "LLM & Generative AI",
            "items": ["Claude API", "Hugging Face Inference API", "Prompt Engineering", "LangChain", "RAG Pipelines", "LangGraph", "MCP", "LangSmith"],
        },
        {
            "category": "Backend & AI Apps",
            "items": ["Python", "FastAPI", "Flask", "Streamlit", "REST API Design", "SQL / SQLite"],
        },
        {
            "category": "Local LLM & Deployment",
            "items": ["Ollama", "Open WebUI", "Docker", "Linux (Ubuntu)", "Git & GitHub"],
        },
        {
            "category": "Frontend & Dashboards",
            "items": ["React.js", "JavaScript", "Recharts", "Node.js Basics"],
        },
        {
            "category": "Automation & ML/DL",
            "items": ["Selenium", "BeautifulSoup", "OpenCV", "Tesseract OCR", "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "Keras"],
        },
    ],
}

SERVICES = [
    {
        "id": "llm-rag-apps",
        "title": "Custom LLM Apps & RAG Chatbots",
        "tagline": "Turn your documents, PDFs, or workflows into smart AI assistants.",
        "description": (
            "End-to-end AI web apps powered by Claude API or Hugging Face with FastAPI backends "
            "and clean React/Streamlit interfaces—including document Q&A, resume/text scoring, "
            "and structured JSON/CSV extraction."
        ),
        "deliverables": [
            "FastAPI / Flask REST API backend",
            "Interactive Streamlit or React frontend",
            "Prompt engineering & RAG retrieval setup",
            "Structured export (JSON / CSV / PDF reports)",
        ],
        "tech": ["Python", "FastAPI", "Claude API", "LangChain / RAG", "Streamlit"],
        "starting_price_inr": "₹12,000",
        "starting_price_usd": "$150",
        "turnaround": "5–10 days",
    },
    {
        "id": "local-private-ai",
        "title": "Private Self-Hosted AI (Ollama)",
        "tagline": "Run AI on your own server or laptop with zero external API fees.",
        "description": (
            "Privacy-first local LLM deployment using Ollama, Open WebUI, and Docker for "
            "companies that cannot send confidential documents to external cloud APIs."
        ),
        "deliverables": [
            "Dockerized Ollama + Open WebUI setup",
            "Private document analysis workspace",
            "Model tuning & system prompt presets",
            "Deployment guide & handover walkthrough",
        ],
        "tech": ["Ollama", "Open WebUI", "Docker", "Linux (Ubuntu)"],
        "starting_price_inr": "₹10,000",
        "starting_price_usd": "$120",
        "turnaround": "3–5 days",
    },
    {
        "id": "scraping-dashboards",
        "title": "Web Scraping & Intelligence Dashboards",
        "tagline": "Automatically monitor portals, extract data, and surface alerts.",
        "description": (
            "Automated Python pipelines (Selenium + BeautifulSoup + OCR) paired with clean "
            "React or FastAPI dashboards so you never miss tenders, leads, or market updates."
        ),
        "deliverables": [
            "Automated scraper for static or JS-heavy sites",
            "Keyword filtering & alert pipeline",
            "SQLite / JSON data store + React dashboard",
            "Scheduled refresh & CSV/Excel export",
        ],
        "tech": ["Python", "Selenium", "BeautifulSoup", "React.js", "SQLite"],
        "starting_price_inr": "₹10,000",
        "starting_price_usd": "$120",
        "turnaround": "4–7 days",
    },
    {
        "id": "workflow-automation",
        "title": "AI Workflow & Meeting Automation",
        "tagline": "Automate repetitive text, speech, OCR, and media processing tasks.",
        "description": (
            "Custom Python & Flask multi-pipeline automation tools—from speech-to-text meeting "
            "summarizers with action-item extraction to OCR document pipelines and media automation."
        ),
        "deliverables": [
            "Custom Python/Flask automation pipeline",
            "Speech-to-text, OCR, or LLM summarization",
            "Reliable subprocess & timeout handling",
            "Simple web UI or CLI for your team",
        ],
        "tech": ["Python", "Flask", "Claude / HF APIs", "Tesseract OCR", "FFmpeg"],
        "starting_price_inr": "₹8,000",
        "starting_price_usd": "$100",
        "turnaround": "3–7 days",
    },
    {
        "id": "fullstack-mvp",
        "title": "Full-Stack Python + React Dashboards",
        "tagline": "Internal trackers, analytics portals, and ML-backed MVPs.",
        "description": (
            "Clean full-stack web apps with React frontends, FastAPI/SQLite backends, "
            "charts, CRUD workflows, and optional Scikit-learn prediction models."
        ),
        "deliverables": [
            "Responsive React UI with charts (Recharts)",
            "FastAPI REST backend + SQLite database",
            "CRUD workflows & delay/status analytics",
            "Optional ML regression/classification endpoint",
        ],
        "tech": ["React.js", "FastAPI", "SQLite", "Recharts", "Scikit-learn"],
        "starting_price_inr": "₹15,000",
        "starting_price_usd": "$180",
        "turnaround": "7–14 days",
    },
]

PROJECTS = [
    {
        "title": "AI Resume Scanner",
        "category": "LLM & NLP",
        "subtitle": "Full-Stack AI Application",
        "description": "ATS-style resume screening tool with a Streamlit frontend and FastAPI REST API that parses resumes, matches them against job descriptions via NLP, and returns structured relevance scores.",
        "tools": ["Python", "FastAPI", "Streamlit", "NLP"],
    },
    {
        "title": "CAD Video Studio",
        "category": "Automation",
        "subtitle": "Multi-Pipeline Flask Application",
        "description": "Multi-pipeline Flask automation system combining Blender CAD-to-exploded-view rendering, image-to-parallax video, Hugging Face LLM content generation, and reliable subprocess handling.",
        "tools": ["Python", "Flask", "Blender API", "Hugging Face", "FFmpeg"],
    },
    {
        "title": "Meeting Assistant",
        "category": "LLM & NLP",
        "subtitle": "LLM-Powered Automation Tool",
        "description": "Speech-to-text meeting summarizer built with Google Speech Recognition and the Claude API, exporting structured JSON/CSV action items and executive summaries.",
        "tools": ["Python", "Claude API", "Speech Recognition"],
    },
    {
        "title": "Tender Intelligence Dashboard",
        "category": "Scraping & Dashboards",
        "subtitle": "React + Automation Dashboard",
        "description": "React-based tender tracking dashboard backed by a Selenium + BeautifulSoup Python pipeline that monitors JS-heavy portals, filters by keywords, and raises alerts.",
        "tools": ["React", "Python", "Selenium", "BeautifulSoup", "JSON"],
    },
    {
        "title": "CFD Project Dashboard",
        "category": "Scraping & Dashboards",
        "subtitle": "React + FastAPI + SQLite",
        "description": "Full-stack project tracking platform featuring Gantt charts, delay analysis, and complete CRUD workflows using React, FastAPI, SQLite, and Recharts.",
        "tools": ["React", "FastAPI", "SQLite", "Recharts"],
    },
    {
        "title": "Local AI Assistant (Ollama & Open WebUI)",
        "category": "Local LLM",
        "subtitle": "Self-Hosted LLM Deployment",
        "description": "Configured and deployed private local LLMs using Ollama, Open WebUI, and Docker for secure document analysis without relying on external API calls.",
        "tools": ["Ollama", "Open WebUI", "Docker"],
    },
    {
        "title": "Salary Prediction Model",
        "category": "ML",
        "subtitle": "Machine Learning Pipeline",
        "description": "Supervised regression model trained with Scikit-learn and Pandas to predict employee compensation from experience and role features.",
        "tools": ["Python", "Pandas", "Scikit-learn"],
    },
]

BUDGET_OPTIONS = [
    "₹8,000 – ₹15,000 ($100 – $180)",
    "₹15,000 – ₹35,000 ($180 – $420)",
    "₹35,000 – ₹75,000 ($420 – $900)",
    "₹75,000+ ($900+)",
    "Monthly Retainer",
    "Not sure yet — need guidance",
]

PLAYBOOK_STEPS = [
    {
        "step": 1,
        "title": "Reply Quickly (Within 1–2 Hours)",
        "tanglish_tip": "Client message vantha odane 'Thanks for reaching out' nu quick-a reply pannunga. Fast reply panna client trust udane varum!",
        "actions": [
            "Open the lead in your Dashboard and check which service and budget they selected.",
            "Click 'Generate Reply' to get a customized response and send it to their email.",
            "Ask 2–3 clarifying questions and offer a 15-minute discovery call.",
        ],
    },
    {
        "step": 2,
        "title": "Run a 15-Minute Discovery Call",
        "tanglish_tip": "Call-la technical terms romba pesama, avanga business problem enna, input enna, output epdi venum nu simple-a kelunga.",
        "actions": [
            "What problem are we solving and who will use the tool?",
            "What inputs do you have right now (PDFs, Excel, website URLs, audio, APIs)?",
            "What output format do you want (Web dashboard, CSV/JSON export, chatbot, automated email)?",
            "What is your target deadline and comfortable budget range?",
        ],
    },
    {
        "step": 3,
        "title": "Send a Simple Scope & Price Quote",
        "tanglish_tip": "Start panrathunala clear-ana 1-page scope anuppunga. Eppovum 40% advance vaangitu work start pannunga!",
        "actions": [
            "List exact deliverables (e.g., 'FastAPI backend + Streamlit UI + 2 rounds of revisions').",
            "Split payment safely: 40% Advance to start, 30% Mid-demo, 30% Final handover.",
            "Mention what is NOT included so scope doesn't keep growing for free.",
        ],
    },
    {
        "step": 4,
        "title": "Build in Milestones & Show Early Demo",
        "tanglish_tip": "Full project mudichitu kaatama, 2–3 days-la oru working prototype/screenshot kaatunga. Clients romba happy aaguvanga.",
        "actions": [
            "Use a private GitHub repo and keep `.env` keys separate from code.",
            "Share a 2-minute screen recording or live preview mid-way for early feedback.",
            "Test edge cases (empty files, API timeouts, error messages).",
        ],
    },
    {
        "step": 5,
        "title": "Handover, Payment & Ask for Review",
        "tanglish_tip": "Final payment vanthathum code + README handover pannunga. Koodave oru short testimonial ketu website-la add pannunga!",
        "actions": [
            "Send final code ZIP / GitHub transfer + simple setup README.",
            "Record a short 'How to run & use' walkthrough video for non-technical clients.",
            "Collect final 30% payment (UPI / Bank Transfer for India, Wise / PayPal / Razorpay for international).",
            "Politely ask for a 2-line testimonial you can showcase on your portfolio.",
        ],
    },
]

LAUNCH_CHECKLIST = [
    {"id": "profile_review", "label": "Review your live portfolio page & verify phone/email/GitHub links"},
    {"id": "test_lead", "label": "Submit 1 test inquiry from your portfolio to see it arrive in the Dashboard"},
    {"id": "smtp_setup", "label": "Optional: Add Gmail App Password in Settings to receive instant email alerts"},
    {"id": "github_pins", "label": "Pin your top 3 projects (AI Resume Scanner, Tender Dashboard, Meeting Assistant) on GitHub"},
    {"id": "share_link", "label": "Share your portfolio link on LinkedIn & outreach messages to start collecting clients"},
]
