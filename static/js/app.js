const state = {
  contacts: [],
  editingId: null,
};

const elements = {
  contactList: document.querySelector("#contactList"),
  contactForm: document.querySelector("#contactForm"),
  contactId: document.querySelector("#contactId"),
  formTitle: document.querySelector("#formTitle"),
  formMessage: document.querySelector("#formMessage"),
  searchInput: document.querySelector("#searchInput"),
  relationshipFilter: document.querySelector("#relationshipFilter"),
  statusFilter: document.querySelector("#statusFilter"),
  sortFilter: document.querySelector("#sortFilter"),
  resetButton: document.querySelector("#resetButton"),
  newContactButtons: document.querySelectorAll(".js-new-contact"),
  globalSearch: document.querySelector("#globalSearch"),
  calendarTitle: document.querySelector("#calendarTitle"),
  calendarViewButtons: document.querySelector("#calendarViewButtons"),
  calendarGrid: document.querySelector("#calendarGrid"),
  noteEditor: document.querySelector("#noteEditor"),
  saveNoteButton: document.querySelector("#saveNoteButton"),
  savedNotes: document.querySelector("#savedNotes"),
  settingButtons: document.querySelectorAll(".settings-action"),
  importCsvInput: document.querySelector("#importCsvInput"),
  totalContacts: document.querySelector("#totalContacts"),
  clientContacts: document.querySelector("#clientContacts"),
  priorityContacts: document.querySelector("#priorityContacts"),
  recentContacts: document.querySelector("#recentContacts"),
  todayCount: document.querySelector("#todayCount"),
};

const fields = [
  "name",
  "email",
  "phone",
  "company",
  "relationship",
  "tags",
  "notes",
  "last_contacted",
  "profile_image",
  "location",
  "social_linkedin",
  "social_instagram",
  "social_github",
  "role",
  "birthday",
  "next_follow_up",
  "status",
  "priority",
  "first_met_at",
  "common_interests",
  "preferred_communication",
  "important_details",
  "how_met",
];

function notify(message) {
  let toast = document.querySelector(".toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.className = "toast";
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.classList.add("show");
  window.setTimeout(() => toast.classList.remove("show"), 2600);
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  const data = await response.json();
  if (!response.ok) {
    const message = data?.errors ? Object.values(data.errors).join(" ") : data?.error || "Request failed.";
    throw new Error(message);
  }
  return data;
}

function escapeHtml(value = "") {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatDate(value) {
  if (!value) return "No touchpoint yet";
  const date = new Date(`${value}T00:00:00`);
  return date.toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" });
}

function daysSince(value) {
  if (!value) return Number.POSITIVE_INFINITY;
  const today = new Date();
  const last = new Date(`${value}T00:00:00`);
  return Math.floor((today - last) / 86400000);
}

function updateMetrics() {
  const total = state.contacts.length;
  const clients = state.contacts.filter((contact) => contact.relationship === "Client").length;
  const priority = state.contacts.filter((contact) => contact.tags.includes("priority") || contact.priority === "High").length;
  const recent = state.contacts.filter((contact) => daysSince(contact.last_contacted) <= 14).length;
  const followUps = state.contacts.filter((contact) => daysSince(contact.last_contacted) > 21).length;

  if (elements.totalContacts) elements.totalContacts.textContent = total;
  if (elements.clientContacts) elements.clientContacts.textContent = clients;
  if (elements.priorityContacts) elements.priorityContacts.textContent = priority;
  if (elements.recentContacts) elements.recentContacts.textContent = recent;
  if (elements.todayCount) elements.todayCount.textContent = `${followUps} follow up${followUps === 1 ? "" : "s"}`;
}

function contactCard(contact) {
  const tags = contact.tags.map((tag) => `<span class="pill tag">${escapeHtml(tag)}</span>`).join("");
  const avatar = contact.profile_image
    ? `<img class="contact-avatar" src="${escapeHtml(contact.profile_image)}" alt="">`
    : `<span class="contact-avatar">${escapeHtml(contact.name.slice(0, 1))}</span>`;
  return `
    <article class="contact-card">
      <div class="contact-card-header">
        <div class="contact-title">
          ${avatar}
          <div>
            <h3><a href="/contacts/${contact.id}">${escapeHtml(contact.name)}</a></h3>
            <p>${escapeHtml(contact.email)}${contact.phone ? ` | ${escapeHtml(contact.phone)}` : ""}</p>
          </div>
        </div>
        <div class="card-actions">
          <button class="icon-button" type="button" title="Edit ${escapeHtml(contact.name)}" data-action="edit" data-id="${contact.id}">Edit</button>
          <button class="icon-button danger" type="button" title="Delete ${escapeHtml(contact.name)}" data-action="delete" data-id="${contact.id}">Del</button>
        </div>
      </div>
      <div class="contact-meta">
        <span class="pill">${escapeHtml(contact.relationship || "Contact")}</span>
        ${contact.company ? `<span class="pill">${escapeHtml(contact.company)}</span>` : ""}
        ${contact.role ? `<span class="pill">${escapeHtml(contact.role)}</span>` : ""}
        <span class="pill">${escapeHtml(contact.status || "Active")}</span>
        <span class="pill">${escapeHtml(contact.priority || "Medium")} priority</span>
        <span class="pill">${formatDate(contact.last_contacted)}</span>
        ${contact.next_follow_up ? `<span class="pill">Next: ${formatDate(contact.next_follow_up)}</span>` : ""}
        ${tags}
      </div>
      <p>${escapeHtml(contact.notes || "No notes yet.")}</p>
    </article>
  `;
}

function renderContacts() {
  updateMetrics();
  if (state.contacts.length === 0) {
    elements.contactList.innerHTML = '<div class="empty-state">No contacts found. Add one to start building your network.</div>';
    return;
  }

  elements.contactList.innerHTML = state.contacts.map(contactCard).join("");
}

async function loadContacts() {
  if (!elements.contactList) return;
  const initialParams = new URLSearchParams(window.location.search);
  if (initialParams.get("q") && elements.searchInput && !elements.searchInput.value) {
    elements.searchInput.value = initialParams.get("q");
  }
  const params = new URLSearchParams();
  if (elements.searchInput?.value.trim()) params.set("q", elements.searchInput.value.trim());
  if (elements.relationshipFilter?.value) params.set("relationship", elements.relationshipFilter.value);
  if (elements.statusFilter?.value) params.set("status", elements.statusFilter.value);
  if (elements.sortFilter?.value) params.set("sort", elements.sortFilter.value);

  elements.contactList.innerHTML = '<div class="empty-state">Loading contacts...</div>';
  state.contacts = await requestJson(`/api/contacts?${params.toString()}`);
  renderContacts();
}

function downloadFile(filename, content, type = "text/plain") {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

function toCsvValue(value) {
  return `"${String(value ?? "").replaceAll('"', '""')}"`;
}

async function exportContactsCsv() {
  const contacts = await requestJson("/api/contacts");
  const headers = fields;
  const rows = contacts.map((contact) =>
    headers.map((field) => toCsvValue(Array.isArray(contact[field]) ? contact[field].join(", ") : contact[field])).join(",")
  );
  downloadFile("connectly-contacts.csv", [headers.join(","), ...rows].join("\n"), "text/csv");
  notify("Contacts exported as CSV.");
}

async function exportBackupJson() {
  const contacts = await requestJson("/api/contacts");
  downloadFile(
    "connectly-backup.json",
    JSON.stringify({ exported_at: new Date().toISOString(), contacts }, null, 2),
    "application/json"
  );
  notify("Backup downloaded.");
}

function parseCsvLine(line) {
  const values = [];
  let current = "";
  let quoted = false;
  for (let index = 0; index < line.length; index += 1) {
    const char = line[index];
    const next = line[index + 1];
    if (char === '"' && quoted && next === '"') {
      current += '"';
      index += 1;
    } else if (char === '"') {
      quoted = !quoted;
    } else if (char === "," && !quoted) {
      values.push(current);
      current = "";
    } else {
      current += char;
    }
  }
  values.push(current);
  return values;
}

async function importContactsCsv(file) {
  const text = await file.text();
  const lines = text.split(/\r?\n/).filter(Boolean);
  const headers = parseCsvLine(lines.shift() || "");
  let imported = 0;
  for (const line of lines) {
    const values = parseCsvLine(line);
    const payload = headers.reduce((record, header, index) => {
      record[header] = values[index] || "";
      return record;
    }, {});
    if (payload.name && payload.email) {
      await requestJson("/api/contacts", { method: "POST", body: JSON.stringify(payload) });
      imported += 1;
    }
  }
  notify(`${imported} contacts imported.`);
}

async function loadEditableContact() {
  if (!elements.contactForm) return;
  const params = new URLSearchParams(window.location.search);
  const editId = params.get("edit");
  if (!editId) return;
  try {
    const contact = await requestJson(`/api/contacts/${editId}`);
    setForm(contact);
    if (elements.formMessage) elements.formMessage.textContent = `Editing ${contact.name}`;
  } catch (error) {
    if (elements.formMessage) elements.formMessage.textContent = error.message;
  }
}

function getFormData() {
  return fields.reduce((payload, field) => {
    const input = document.querySelector(`#${field}`);
    payload[field] = input ? input.value.trim() : "";
    return payload;
  }, {});
}

function setForm(contact) {
  state.editingId = contact?.id || null;
  elements.contactId.value = contact?.id || "";
  elements.formTitle.textContent = contact ? "Edit contact" : "Add contact";
  fields.forEach((field) => {
    const value = field === "tags" && Array.isArray(contact?.tags) ? contact.tags.join(", ") : contact?.[field] || "";
    const input = document.querySelector(`#${field}`);
    if (input) input.value = value;
  });
  if (elements.formMessage) elements.formMessage.textContent = contact ? `Editing ${contact.name}` : "";
}

async function saveContact(event) {
  event.preventDefault();
  elements.formMessage.textContent = "Saving...";

  const id = elements.contactId.value;
  const payload = getFormData();
  const method = id ? "PUT" : "POST";
  const url = id ? `/api/contacts/${id}` : "/api/contacts";

  try {
    await requestJson(url, {
      method,
      body: JSON.stringify(payload),
    });
    setForm(null);
    elements.contactForm.reset();
    elements.formMessage.textContent = "Saved.";
    if (elements.contactList) {
      await loadContacts();
    } else {
      window.location.href = "/contacts";
    }
  } catch (error) {
    elements.formMessage.textContent = error.message;
  }
}

async function handleContactAction(event) {
  const button = event.target.closest("button[data-action]");
  if (!button) return;

  const id = Number(button.dataset.id);
  const contact = state.contacts.find((item) => item.id === id);
  if (!contact) return;

  if (button.dataset.action === "edit") {
    const formPanel = document.querySelector(".form-panel");
    if (formPanel) {
      setForm(contact);
      formPanel.scrollIntoView({ behavior: "smooth", block: "start" });
    } else {
      window.location.href = `/contacts/new?edit=${id}`;
    }
  }

  if (button.dataset.action === "delete") {
    const confirmed = window.confirm(`Delete ${contact.name}?`);
    if (!confirmed) return;
    await requestJson(`/api/contacts/${id}`, { method: "DELETE" });
    await loadContacts();
  }
}

function debounce(fn, delay = 250) {
  let timer;
  return (...args) => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => fn(...args), delay);
  };
}

if (elements.contactForm) elements.contactForm.addEventListener("submit", saveContact);
if (elements.contactList) elements.contactList.addEventListener("click", handleContactAction);
if (elements.searchInput) elements.searchInput.addEventListener("input", debounce(loadContacts));
if (elements.relationshipFilter) elements.relationshipFilter.addEventListener("change", loadContacts);
if (elements.statusFilter) elements.statusFilter.addEventListener("change", loadContacts);
if (elements.sortFilter) elements.sortFilter.addEventListener("change", loadContacts);
if (elements.resetButton) {
  elements.resetButton.addEventListener("click", () => {
    elements.contactForm.reset();
    setForm(null);
  });
}
elements.newContactButtons.forEach((button) => {
  button.addEventListener("click", () => {
    setForm(null);
    const formPanel = document.querySelector(".form-panel");
    if (formPanel) {
      formPanel.scrollIntoView({ behavior: "smooth", block: "start" });
    } else {
      window.location.href = "/contacts/new";
    }
  });
});

if (elements.contactList) {
  loadContacts().catch((error) => {
    elements.contactList.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
  });
}
loadEditableContact();

if (elements.globalSearch) {
  elements.globalSearch.addEventListener("keydown", (event) => {
    if (event.key !== "Enter") return;
    const query = elements.globalSearch.value.trim();
    if (query) {
      window.location.href = `/contacts?q=${encodeURIComponent(query)}`;
    } else {
      notify("Type a name, note, tag, or task to search.");
    }
  });
}

function setCalendarView(view) {
  if (!elements.calendarGrid || !elements.calendarTitle) return;
  const titles = { month: "Monthly view", week: "Weekly view", day: "Daily view" };
  elements.calendarTitle.textContent = titles[view] || "Calendar view";
  elements.calendarGrid.dataset.view = view;
  elements.calendarGrid.querySelectorAll("div").forEach((day) => {
    day.hidden = view === "week" ? day.dataset.week !== "4" : view === "day" ? day.querySelector("strong")?.textContent !== "23" : false;
  });
  elements.calendarViewButtons?.querySelectorAll("button").forEach((button) => {
    button.classList.toggle("active", button.dataset.calendarView === view);
  });
  notify(`Calendar switched to ${view} view.`);
}

elements.calendarViewButtons?.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-calendar-view]");
  if (button) setCalendarView(button.dataset.calendarView);
});

function renderSavedNotes() {
  if (!elements.savedNotes) return;
  const notes = JSON.parse(localStorage.getItem("connectly_notes") || "[]");
  elements.savedNotes.innerHTML = notes
    .map((note) => `<article class="saved-note"><strong>${escapeHtml(note.title)}</strong><p>${escapeHtml(note.body)}</p><small>${escapeHtml(note.date)}</small></article>`)
    .join("");
}

elements.saveNoteButton?.addEventListener("click", () => {
  const body = elements.noteEditor?.value.trim();
  if (!body) {
    notify("Write a note before saving.");
    return;
  }
  const notes = JSON.parse(localStorage.getItem("connectly_notes") || "[]");
  notes.unshift({
    title: body.split("\n")[0].replace(/^#+\s*/, "").slice(0, 60) || "Untitled note",
    body,
    date: new Date().toLocaleString(),
  });
  localStorage.setItem("connectly_notes", JSON.stringify(notes.slice(0, 12)));
  elements.noteEditor.value = "";
  renderSavedNotes();
  notify("Note saved.");
});
renderSavedNotes();

function applyTheme() {
  document.body.classList.toggle("dark-mode", localStorage.getItem("connectly_theme") === "dark");
}

async function handleSetting(setting) {
  if (setting === "Profile settings") {
    notify("Profile settings saved locally for this demo workspace.");
  } else if (setting === "Theme settings") {
    const next = localStorage.getItem("connectly_theme") === "dark" ? "light" : "dark";
    localStorage.setItem("connectly_theme", next);
    applyTheme();
    notify(`${next === "dark" ? "Dark" : "Light"} mode enabled.`);
  } else if (setting === "Notification settings") {
    localStorage.setItem("connectly_notifications", "enabled");
    notify("Reminder notifications enabled in workspace settings.");
  } else if (setting === "Data backup") {
    await exportBackupJson();
  } else if (setting === "Export contacts") {
    await exportContactsCsv();
  } else if (setting === "Import contacts") {
    elements.importCsvInput?.click();
  } else if (setting === "Privacy settings") {
    const enabled = localStorage.getItem("connectly_privacy") !== "on";
    localStorage.setItem("connectly_privacy", enabled ? "on" : "off");
    notify(`Privacy mode ${enabled ? "enabled" : "disabled"}.`);
  } else if (setting === "Change password") {
    notify("Password changes are handled from the account settings flow in a production build.");
  } else if (setting === "Reset data") {
    const confirmed = window.confirm("Reset all contacts in this workspace? This cannot be undone.");
    if (!confirmed) return;
    await requestJson("/api/contacts", { method: "DELETE" });
    notify("All contacts reset.");
  }
}

elements.settingButtons.forEach((button) => {
  button.addEventListener("click", () => {
    handleSetting(button.dataset.setting).catch((error) => notify(error.message));
  });
});

elements.importCsvInput?.addEventListener("change", (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  importContactsCsv(file).catch((error) => notify(error.message));
  event.target.value = "";
});

applyTheme();
