const state = {
  profile: null,
  services: [],
  projects: [],
  activeCategory: "All",
};

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

async function loadPortfolio() {
  const res = await fetch("/api/profile");
  const data = await res.json();
  state.profile = data.profile;
  state.services = data.services;
  state.projects = data.projects;

  document.getElementById("year").textContent = new Date().getFullYear();
  document.getElementById("availability-text").textContent = data.profile.availability;
  document.getElementById("hero-summary").textContent = data.profile.summary;

  renderServices(data.services);
  renderProjectFilters(data.projects);
  renderProjects("All");
  renderExperienceAndSkills(data.profile);
  populateFormOptions(data.services, data.budget_options);
  renderDirectContact(data.profile);
}

function renderServices(services) {
  const grid = document.getElementById("services-grid");
  grid.innerHTML = services
    .map(
      (s) => `
      <article class="card service-card">
        <div class="service-top">
          <h3>${escapeHtml(s.title)}</h3>
          <span class="service-price">From ${escapeHtml(s.starting_price_inr)} / ${escapeHtml(s.starting_price_usd)}</span>
        </div>
        <p class="tagline">${escapeHtml(s.tagline)}</p>
        <p class="card-desc">${escapeHtml(s.description)}</p>
        <ul class="deliverables">
          ${s.deliverables.map((d) => `<li>${escapeHtml(d)}</li>`).join("")}
        </ul>
        <div class="pill-row">
          ${s.tech.map((t) => `<span class="pill">${escapeHtml(t)}</span>`).join("")}
        </div>
        <div class="service-footer">
          <span class="turnaround">⏱ Turnaround: ${escapeHtml(s.turnaround)}</span>
          <button type="button" class="btn btn-dark btn-sm" onclick="selectService('${escapeHtml(s.id)}')">
            Request This →
          </button>
        </div>
      </article>
    `
    )
    .join("");
}

window.selectService = function (serviceId) {
  const select = document.getElementById("service_id");
  select.value = serviceId;
  document.getElementById("contact").scrollIntoView({ behavior: "smooth" });
  setTimeout(() => document.getElementById("client_name").focus(), 450);
};

function renderProjectFilters(projects) {
  const categories = ["All", ...new Set(projects.map((p) => p.category))];
  const container = document.getElementById("project-filters");
  container.innerHTML = categories
    .map(
      (cat) =>
        `<button type="button" class="tab-btn ${cat === state.activeCategory ? "active" : ""}" onclick="filterProjects('${escapeHtml(cat)}')">${escapeHtml(cat)}</button>`
    )
    .join("");
}

window.filterProjects = function (category) {
  state.activeCategory = category;
  renderProjectFilters(state.projects);
  renderProjects(category);
};

function renderProjects(category) {
  const list =
    category === "All"
      ? state.projects
      : state.projects.filter((p) => p.category === category);
  const grid = document.getElementById("projects-grid");
  grid.innerHTML = list
    .map(
      (p) => `
      <article class="card">
        <div class="project-cat">${escapeHtml(p.category)} · ${escapeHtml(p.subtitle)}</div>
        <h3>${escapeHtml(p.title)}</h3>
        <p class="card-desc">${escapeHtml(p.description)}</p>
        <div class="pill-row" style="margin-top:auto;margin-bottom:0;">
          ${p.tools.map((t) => `<span class="pill">${escapeHtml(t)}</span>`).join("")}
        </div>
      </article>
    `
    )
    .join("");
}

function renderExperienceAndSkills(profile) {
  const expEl = document.getElementById("experience-block");
  expEl.innerHTML = profile.experience
    .map(
      (e) => `
      <div style="margin-top:12px;">
        <strong>${escapeHtml(e.role)}</strong>
        <div class="exp-meta">${escapeHtml(e.company)} · ${escapeHtml(e.period)}</div>
        <ul class="exp-list">
          ${e.highlights.map((h) => `<li>${escapeHtml(h)}</li>`).join("")}
        </ul>
      </div>
    `
    )
    .join("");

  const edu = profile.education;
  document.getElementById("education-block").innerHTML = `
    <strong>${escapeHtml(edu.degree)}</strong>
    <div style="font-size:0.88rem;color:var(--ink-muted);margin:4px 0 8px;">${escapeHtml(edu.institution)}</div>
    <div class="pill-row" style="margin-bottom:0;">
      ${edu.coursework.map((c) => `<span class="pill">${escapeHtml(c)}</span>`).join("")}
    </div>
  `;

  document.getElementById("skills-block").innerHTML = profile.skill_groups
    .map(
      (g) => `
      <div class="skill-group">
        <div class="skill-group-title">${escapeHtml(g.category)}</div>
        <div class="pill-row" style="margin-bottom:0;">
          ${g.items.map((item) => `<span class="pill">${escapeHtml(item)}</span>`).join("")}
        </div>
      </div>
    `
    )
    .join("");
}

function populateFormOptions(services, budgetOptions) {
  const serviceSelect = document.getElementById("service_id");
  serviceSelect.innerHTML = services
    .map((s) => `<option value="${escapeHtml(s.id)}">${escapeHtml(s.title)} (From ${escapeHtml(s.starting_price_inr)})</option>`)
    .join("");

  const budgetSelect = document.getElementById("budget");
  budgetSelect.innerHTML = budgetOptions
    .map((b) => `<option value="${escapeHtml(b)}">${escapeHtml(b)}</option>`)
    .join("");
}

function renderDirectContact(profile) {
  const topmateBtn = document.getElementById("topmate-hero-btn");
  if (topmateBtn && profile.topmate) {
    topmateBtn.href = profile.topmate;
  }
  document.getElementById("direct-contact").innerHTML = `
    <div><strong>Email:</strong> <a href="mailto:${escapeHtml(profile.email)}" style="color:var(--primary);">${escapeHtml(profile.email)}</a></div>
    <div><strong>Phone / WhatsApp:</strong> ${escapeHtml(profile.phone)}</div>
    <div><strong>Topmate (1:1 Call):</strong> <a href="${escapeHtml(profile.topmate)}" target="_blank" rel="noopener" style="color:var(--primary);">${escapeHtml(profile.topmate)}</a></div>
    <div><strong>GitHub:</strong> <a href="${escapeHtml(profile.github)}" target="_blank" rel="noopener" style="color:var(--primary);">${escapeHtml(profile.github)}</a></div>
    <div><strong>LinkedIn:</strong> <a href="${escapeHtml(profile.linkedin)}" target="_blank" rel="noopener" style="color:var(--primary);">${escapeHtml(profile.linkedin)}</a></div>
  `;
}

document.getElementById("lead-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = document.getElementById("submit-btn");
  const feedback = document.getElementById("form-feedback");
  btn.disabled = true;
  btn.textContent = "Submitting Inquiry...";
  feedback.className = "hidden";

  const formData = new FormData(e.target);
  const payload = Object.fromEntries(formData.entries());

  try {
    const res = await fetch("/api/leads", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Could not submit your request. Please check your fields.");
    }
    feedback.className = "alert alert-success";
    feedback.innerHTML = `
      <strong>Inquiry Received!</strong> Thank you, ${escapeHtml(data.lead.client_name)}.
      Your project request for <strong>${escapeHtml(data.lead.service_title)}</strong> has been submitted—Divya will review your brief and reply within 24 hours.
    `;
    e.target.reset();
  } catch (err) {
    feedback.className = "alert alert-error";
    feedback.textContent = err.message;
  } finally {
    btn.disabled = false;
    btn.textContent = "Send Project Inquiry →";
  }
});

loadPortfolio();
