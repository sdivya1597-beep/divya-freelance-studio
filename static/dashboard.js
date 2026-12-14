const dashState = {
  leads: [],
  selectedLeadId: null,
  activeStatusFilter: "All",
  statuses: [],
  services: [],
  needsSetup: false,
};

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

// Tab switching
document.querySelectorAll(".dash-tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".dash-tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.add("hidden"));
    btn.classList.add("active");
    document.getElementById(btn.dataset.tab).classList.remove("hidden");
  });
});

async function checkAuthAndBoot() {
  const res = await fetch("/api/auth/status");
  const auth = await res.json();
  const authGate = document.getElementById("auth-gate");
  const mainEl = document.getElementById("dashboard-main");
  const logoutBtn = document.getElementById("logout-btn");

  if (auth.authenticated) {
    authGate.classList.add("hidden");
    mainEl.classList.remove("hidden");
    logoutBtn.classList.remove("hidden");
    await initDashboard();
    return;
  }

  mainEl.classList.add("hidden");
  logoutBtn.classList.add("hidden");
  authGate.classList.remove("hidden");
  dashState.needsSetup = auth.needs_setup;

  if (auth.needs_setup) {
    document.getElementById("auth-kicker").textContent = "First-Time Security Setup";
    document.getElementById("auth-title").textContent = "Create Your Dashboard Password";
    document.getElementById("auth-desc").textContent =
      "Set a private password so only you can view client leads, Gmail sync, and settings when you put this site online.";
    document.getElementById("auth-submit-btn").textContent = "Set Password & Open Dashboard";
  } else {
    document.getElementById("auth-kicker").textContent = "Protected Workspace";
    document.getElementById("auth-title").textContent = "Sign In to Your Dashboard";
    document.getElementById("auth-desc").textContent =
      "Enter your dashboard password to view client leads, reply templates, and email settings.";
    document.getElementById("auth-submit-btn").textContent = "Unlock Dashboard";
  }
}

document.getElementById("auth-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const password = document.getElementById("auth-password").value;
  const errEl = document.getElementById("auth-error");
  errEl.classList.add("hidden");

  const endpoint = dashState.needsSetup ? "/api/auth/setup" : "/api/auth/login";
  const res = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password }),
  });
  const data = await res.json();
  if (!res.ok) {
    errEl.textContent = data.detail || "Authentication failed.";
    errEl.classList.remove("hidden");
    return;
  }
  document.getElementById("auth-password").value = "";
  await checkAuthAndBoot();
});

window.logoutDashboard = async function () {
  await fetch("/api/auth/logout", { method: "POST" });
  await checkAuthAndBoot();
};

async function initDashboard() {
  await Promise.all([loadLeads(), loadPlaybook(), loadSettings()]);
}

window.loadLeads = async function () {
  const url =
    dashState.activeStatusFilter === "All"
      ? "/api/leads"
      : `/api/leads?status=${encodeURIComponent(dashState.activeStatusFilter)}`;
  const res = await fetch(url);
  if (res.status === 401) {
    await checkAuthAndBoot();
    return;
  }
  const data = await res.json();

  dashState.leads = data.leads;
  dashState.statuses = data.statuses;

  document.getElementById("kpi-total").textContent = data.stats.total;
  document.getElementById("kpi-new").textContent = data.stats.new;
  document.getElementById("kpi-active").textContent = data.stats.active;
  document.getElementById("kpi-won").textContent = data.stats.won;
  document.getElementById("tab-lead-count").textContent = data.stats.total;

  renderStatusFilters(["All", ...data.statuses]);
  renderLeadList(data.leads);

  if (data.leads.length > 0) {
    const stillExists = data.leads.some((l) => l.id === dashState.selectedLeadId);
    selectLead(stillExists ? dashState.selectedLeadId : data.leads[0].id);
  } else {
    document.getElementById("lead-detail").innerHTML =
      '<div style="color:var(--ink-muted);">No leads in this filter yet. Share your portfolio link or submit a test inquiry!</div>';
  }
};

function renderStatusFilters(filters) {
  document.getElementById("status-filters").innerHTML = filters
    .map(
      (f) =>
        `<button type="button" class="tab-btn ${f === dashState.activeStatusFilter ? "active" : ""}" onclick="setStatusFilter('${escapeHtml(f)}')">${escapeHtml(f)}</button>`
    )
    .join("");
}

window.setStatusFilter = function (status) {
  dashState.activeStatusFilter = status;
  loadLeads();
};

function statusBadgeClass(status) {
  if (status === "New") return "badge-new";
  if (status === "Won") return "badge-won";
  return "badge-active";
}

function renderLeadList(leads) {
  const container = document.getElementById("lead-list");
  if (!leads.length) {
    container.innerHTML = '<div class="card" style="color:var(--ink-muted);">No inquiries match this filter.</div>';
    return;
  }
  container.innerHTML = leads
    .map(
      (l) => `
      <div class="lead-item ${l.id === dashState.selectedLeadId ? "selected" : ""}" onclick="selectLead(${l.id})">
        <div class="lead-top">
          <strong>${escapeHtml(l.client_name)}</strong>
          <div style="display:flex;gap:6px;align-items:center;">
            ${l.is_demo ? '<span class="badge badge-demo">Sample</span>' : ""}
            <span class="badge ${statusBadgeClass(l.status)}">${escapeHtml(l.status)}</span>
          </div>
        </div>
        <div style="font-size:0.86rem;color:var(--primary);font-weight:600;margin-bottom:4px;">
          ${escapeHtml(l.service_title)} · Fit ${l.fit_score}%
        </div>
        <div style="font-size:0.84rem;color:var(--ink-muted);">
          ${escapeHtml(l.budget)} · ⏱ ${escapeHtml(l.timeline)}
        </div>
        <div style="font-size:0.82rem;color:var(--ink-subtle);margin-top:6px;">
          ${escapeHtml(l.project_brief.slice(0, 110))}${l.project_brief.length > 110 ? "..." : ""}
        </div>
      </div>
    `
    )
    .join("");
}

window.selectLead = async function (leadId) {
  dashState.selectedLeadId = leadId;
  renderLeadList(dashState.leads);
  const lead = dashState.leads.find((l) => l.id === leadId);
  if (!lead) return;

  const tplRes = await fetch(`/api/leads/${leadId}/reply-template`);
  const tpl = await tplRes.json();

  const mailtoUrl = `mailto:${encodeURIComponent(lead.client_email)}?subject=${encodeURIComponent(tpl.subject)}&body=${encodeURIComponent(tpl.discovery_reply)}`;

  document.getElementById("lead-detail").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:12px;">
      <div>
        <h3 style="margin:0;">${escapeHtml(lead.client_name)}</h3>
        <div style="font-size:0.86rem;color:var(--ink-muted);">
          ${escapeHtml(lead.client_email)} ${lead.company ? "· " + escapeHtml(lead.company) : ""}
          ${lead.phone_or_whatsapp ? "· " + escapeHtml(lead.phone_or_whatsapp) : ""}
        </div>
      </div>
      <span class="badge badge-won">Resume Fit: ${lead.fit_score}%</span>
    </div>

    <div class="pill-row" style="margin-bottom:12px;">
      ${lead.matched_skills.map((s) => `<span class="pill">${escapeHtml(s)}</span>`).join("")}
    </div>

    <div style="font-size:0.88rem;background:var(--bg);padding:12px;border-radius:10px;border:1px solid var(--border);margin-bottom:14px;">
      <div><strong>Service:</strong> ${escapeHtml(lead.service_title)}</div>
      <div><strong>Budget:</strong> ${escapeHtml(lead.budget)} | <strong>Timeline:</strong> ${escapeHtml(lead.timeline)}</div>
      <div><strong>Preferred Contact:</strong> ${escapeHtml(lead.preferred_contact)}</div>
      <hr style="border:none;border-top:1px solid var(--border);margin:8px 0;" />
      <div style="white-space:pre-wrap;color:var(--ink-muted);">${escapeHtml(lead.project_brief)}</div>
    </div>

    <div class="form-grid" style="margin-bottom:12px;">
      <div class="field">
        <label for="detail-status">Pipeline Status</label>
        <select id="detail-status">
          ${dashState.statuses.map((s) => `<option value="${escapeHtml(s)}" ${s === lead.status ? "selected" : ""}>${escapeHtml(s)}</option>`).join("")}
        </select>
      </div>
      <div class="field" style="justify-content:flex-end;">
        <button type="button" class="btn btn-dark btn-sm" onclick="saveLeadUpdate(${lead.id})">Save Status &amp; Notes</button>
      </div>
      <div class="field full">
        <label for="detail-notes">Private Notes (Discovery call points, agreed price)</label>
        <textarea id="detail-notes" rows="2" placeholder="Add call notes or agreed milestone amounts...">${escapeHtml(lead.notes)}</textarea>
      </div>
    </div>

    <div style="border-top:1px solid var(--border);padding-top:14px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:8px;">
        <strong style="font-size:0.9rem;">Step 1: Ready-to-Send Discovery Reply</strong>
        <div style="display:flex;gap:6px;">
          <button type="button" class="btn btn-outline btn-sm" onclick="copyText('reply-tpl-box', this)">Copy Reply</button>
          <a href="${mailtoUrl}" class="btn btn-primary btn-sm">Open Email App</a>
        </div>
      </div>
      <div id="reply-tpl-box" class="template-box">${escapeHtml(tpl.discovery_reply)}</div>

      <div style="display:flex;justify-content:space-between;align-items:center;margin:14px 0 8px;flex-wrap:wrap;gap:8px;">
        <strong style="font-size:0.9rem;">Step 2: 1-Page Scope &amp; Proposal Template</strong>
        <button type="button" class="btn btn-outline btn-sm" onclick="copyText('proposal-tpl-box', this)">Copy Proposal</button>
      </div>
      <div id="proposal-tpl-box" class="template-box">${escapeHtml(tpl.proposal_text)}</div>
    </div>

    <div style="margin-top:14px;text-align:right;">
      <button type="button" class="btn btn-outline btn-sm" style="color:var(--rose);border-color:#fecaca;" onclick="deleteLead(${lead.id})">
        Delete Lead
      </button>
    </div>
  `;
};

window.copyText = async function (elementId, btn) {
  const text = document.getElementById(elementId).textContent;
  await navigator.clipboard.writeText(text);
  const old = btn.textContent;
  btn.textContent = "Copied!";
  setTimeout(() => (btn.textContent = old), 1500);
};

window.saveLeadUpdate = async function (leadId) {
  const status = document.getElementById("detail-status").value;
  const notes = document.getElementById("detail-notes").value;
  await fetch(`/api/leads/${leadId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status, notes }),
  });
  await loadLeads();
};

window.deleteLead = async function (leadId) {
  if (!confirm("Delete this lead from your dashboard?")) return;
  await fetch(`/api/leads/${leadId}`, { method: "DELETE" });
  dashState.selectedLeadId = null;
  await loadLeads();
};

// Gmail Inbox Check
window.checkGmailInbox = async function () {
  const btn = document.getElementById("check-mail-btn");
  const banner = document.getElementById("mail-status-banner");
  const results = document.getElementById("mail-results");
  const query = document.getElementById("mail-query").value;

  btn.disabled = true;
  btn.textContent = "Checking Gmail...";
  results.innerHTML = "";

  try {
    const res = await fetch(`/api/mail/check?query=${encodeURIComponent(query)}&max_results=8`);
    const data = await res.json();

    banner.className = data.connected ? "alert alert-success" : "alert alert-info";
    banner.textContent = `${data.account} — ${data.note}`;

    if (!data.messages.length) {
      results.innerHTML = '<div class="card" style="color:var(--ink-muted);">No matching emails found or Gmail sync not connected yet.</div>';
      return;
    }

    results.innerHTML = data.messages
      .map(
        (m, idx) => `
        <div class="mail-card">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;">
            <div>
              <strong>${escapeHtml(m.subject)}</strong>
              <div style="font-size:0.84rem;color:var(--primary);margin-top:2px;">From: ${escapeHtml(m.from)}</div>
              <div style="font-size:0.78rem;color:var(--ink-subtle);">${escapeHtml(m.date)}</div>
            </div>
            <button type="button" class="btn btn-dark btn-sm" onclick="importMail(${idx})">+ Import as Client Lead</button>
          </div>
          <p style="margin:10px 0 0;font-size:0.87rem;color:var(--ink-muted);">${escapeHtml(m.snippet)}</p>
        </div>
      `
      )
      .join("");

    window._lastMailMessages = data.messages;
  } catch (err) {
    banner.className = "alert alert-error";
    banner.textContent = "Failed to check mail: " + err.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "Check Gmail Now";
  }
};

window.importMail = async function (idx) {
  const m = (window._lastMailMessages || [])[idx];
  if (!m) return;
  const res = await fetch("/api/mail/import-lead", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sender: m.from, subject: m.subject, snippet: m.snippet }),
  });
  if (res.ok) {
    alert("Imported into your Client Leads tab!");
    await loadLeads();
  }
};

// Playbook & Pricing Calculator
async function loadPlaybook() {
  const res = await fetch("/api/playbook");
  const data = await res.json();
  dashState.services = data.services;

  renderChecklist(data.checklist);
  renderPlaybookSteps(data.steps);
  setupPricingCalculator(data.services);
}

function renderChecklist(items) {
  document.getElementById("launch-checklist").innerHTML = items
    .map(
      (item) => `
      <label class="checklist-item">
        <input type="checkbox" ${item.completed ? "checked" : ""} onchange="toggleChecklist('${escapeHtml(item.id)}', this.checked)" />
        <span style="font-size:0.9rem;${item.completed ? "text-decoration:line-through;color:var(--ink-subtle);" : ""}">${escapeHtml(item.label)}</span>
      </label>
    `
    )
    .join("");
}

window.toggleChecklist = async function (itemId, completed) {
  const res = await fetch("/api/checklist", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ item_id: itemId, completed }),
  });
  const data = await res.json();
  renderChecklist(data.checklist);
};

function renderPlaybookSteps(steps) {
  document.getElementById("playbook-steps").innerHTML = steps
    .map(
      (s) => `
      <article class="card">
        <div class="section-kicker">Step ${s.step}</div>
        <h3 style="margin:0 0 6px;">${escapeHtml(s.title)}</h3>
        <div class="tanglish-note">${escapeHtml(s.tanglish_tip)}</div>
        <ul class="exp-list">
          ${s.actions.map((a) => `<li>${escapeHtml(a)}</li>`).join("")}
        </ul>
      </article>
    `
    )
    .join("");
}

function setupPricingCalculator(services) {
  const svcSel = document.getElementById("calc-service");
  const scopeSel = document.getElementById("calc-scope");
  svcSel.innerHTML = services
    .map((s) => `<option value="${escapeHtml(s.id)}">${escapeHtml(s.title)}</option>`)
    .join("");

  const updateQuote = () => {
    const svc = services.find((s) => s.id === svcSel.value) || services[0];
    const mult = parseFloat(scopeSel.value);
    const baseInr = parseInt(svc.starting_price_inr.replace(/[^\d]/g, ""), 10) || 10000;
    const baseUsd = parseInt(svc.starting_price_usd.replace(/[^\d]/g, ""), 10) || 120;
    const totalInr = Math.round((baseInr * mult) / 500) * 500;
    const totalUsd = Math.round((baseUsd * mult) / 10) * 10;
    const advInr = Math.round(totalInr * 0.4);
    const midInr = Math.round(totalInr * 0.3);
    const finInr = totalInr - advInr - midInr;

    document.getElementById("calc-output").innerHTML = `
      <strong>Suggested Beginner Quote: ₹${totalInr.toLocaleString("en-IN")} (or $${totalUsd} USD)</strong>
      <div style="margin-top:6px;font-size:0.85rem;">
        Safe Payment Split: <strong>40% Advance (₹${advInr.toLocaleString("en-IN")})</strong> ·
        30% Mid-Demo (₹${midInr.toLocaleString("en-IN")}) ·
        30% Final Handover (₹${finInr.toLocaleString("en-IN")})
      </div>
    `;
  };

  svcSel.addEventListener("change", updateQuote);
  scopeSel.addEventListener("change", updateQuote);
  updateQuote();
}

// Settings
async function loadSettings() {
  const res = await fetch("/api/settings");
  const { settings } = await res.json();
  document.getElementById("owner_email").value = settings.owner_email || "";
  document.getElementById("smtp_user").value = settings.smtp_user || "";
  document.getElementById("email_alerts_enabled").value = settings.email_alerts_enabled || "0";
  document.getElementById("pw-status").textContent = settings.has_app_password
    ? "App password is saved."
    : "No App Password saved yet.";
}

document.getElementById("settings-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = Object.fromEntries(new FormData(e.target).entries());
  const feedback = document.getElementById("settings-feedback");
  const res = await fetch("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    feedback.className = "alert alert-success";
    feedback.textContent = "Email settings saved!";
    document.getElementById("smtp_app_password").value = "";
    await loadSettings();
  } else {
    feedback.className = "alert alert-error";
    feedback.textContent = "Could not save settings.";
  }
});

checkAuthAndBoot();
