const API = "/api";
let habits = [];

async function fetchHabits() {
  const res = await fetch(`${API}/habits`);
  habits = await res.json();
  renderHabits();
}

function renderHabits() {
  const list = document.getElementById("habit-list");
  if (habits.length === 0) {
    list.innerHTML = `<p class="empty-state">No habits yet — add one to get started!</p>`;
    return;
  }
  list.innerHTML = habits.map(habitCard).join("");
  list.querySelectorAll(".habit-checkbox").forEach(el => {
    el.addEventListener("click", e => {
      e.stopPropagation();
      toggleComplete(Number(el.dataset.id), el.classList.contains("checked"));
    });
  });
  list.querySelectorAll(".habit-card").forEach(el => {
    el.addEventListener("click", () => openDetail(Number(el.dataset.id)));
  });
}

function habitCard(h) {
  const checked = h.completed_today ? "checked" : "";
  return `
    <div class="habit-card" data-id="${h.id}">
      <span class="color-dot" style="background:${h.color}"></span>
      <div class="habit-info">
        <h3>${escHtml(h.name)}</h3>
        <span class="streak">🔥 ${h.current_streak ?? 0} day streak</span>
      </div>
      <div class="habit-checkbox ${checked}" data-id="${h.id}"></div>
    </div>`;
}

function escHtml(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

async function toggleComplete(id, wasChecked) {
  const method = wasChecked ? "DELETE" : "POST";
  await fetch(`${API}/habits/${id}/complete`, { method });
  await fetchHabits();
}

function openAddModal() {
  document.getElementById("modal-title").textContent = "Add Habit";
  document.getElementById("habit-id").value = "";
  document.getElementById("habit-name").value = "";
  document.getElementById("habit-desc").value = "";
  document.getElementById("habit-color").value = "#60a5fa";
  document.getElementById("modal-overlay").classList.remove("hidden");
  document.getElementById("habit-name").focus();
}

function openEditModal(h) {
  document.getElementById("modal-title").textContent = "Edit Habit";
  document.getElementById("habit-id").value = h.id;
  document.getElementById("habit-name").value = h.name;
  document.getElementById("habit-desc").value = h.description || "";
  document.getElementById("habit-color").value = h.color || "#60a5fa";
  document.getElementById("modal-overlay").classList.remove("hidden");
  document.getElementById("detail-overlay").classList.add("hidden");
  document.getElementById("habit-name").focus();
}

function closeModal() {
  document.getElementById("modal-overlay").classList.add("hidden");
}

async function saveHabit(e) {
  e.preventDefault();
  const id = document.getElementById("habit-id").value;
  const body = {
    name: document.getElementById("habit-name").value.trim(),
    description: document.getElementById("habit-desc").value.trim(),
    color: document.getElementById("habit-color").value,
  };
  const url = id ? `${API}/habits/${id}` : `${API}/habits`;
  const method = id ? "PUT" : "POST";
  await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  closeModal();
  await fetchHabits();
}

async function openDetail(id) {
  const res = await fetch(`${API}/habits/${id}/stats`);
  const data = await res.json();
  const h = data.habit;

  document.getElementById("detail-name").textContent = h.name;
  document.getElementById("detail-desc").textContent = h.description || "";
  document.getElementById("detail-color-bar").style.background = h.color;
  document.getElementById("detail-current-streak").textContent = data.current_streak;
  document.getElementById("detail-longest-streak").textContent = data.longest_streak;

  const histEl = document.getElementById("detail-history");
  histEl.innerHTML = data.history.length
    ? [...data.history].reverse().map(d => `<li>${d}</li>`).join("")
    : `<li style="color:#94a3b8">No completions yet</li>`;

  document.getElementById("detail-edit").onclick = () => openEditModal(h);
  document.getElementById("detail-delete").onclick = () => deleteHabit(id);
  document.getElementById("detail-overlay").classList.remove("hidden");
}

function closeDetail() {
  document.getElementById("detail-overlay").classList.add("hidden");
}

async function deleteHabit(id) {
  if (!confirm("Delete this habit and all its history?")) return;
  await fetch(`${API}/habits/${id}`, { method: "DELETE" });
  closeDetail();
  await fetchHabits();
}

function setTodayDate() {
  const opts = { weekday: "long", year: "numeric", month: "long", day: "numeric" };
  document.getElementById("today-date").textContent = new Date().toLocaleDateString(undefined, opts);
}

document.addEventListener("DOMContentLoaded", () => {
  setTodayDate();
  fetchHabits();

  document.getElementById("add-btn").addEventListener("click", openAddModal);
  document.getElementById("modal-cancel").addEventListener("click", closeModal);
  document.getElementById("habit-form").addEventListener("submit", saveHabit);
  document.getElementById("modal-overlay").addEventListener("click", e => {
    if (e.target === e.currentTarget) closeModal();
  });
  document.getElementById("detail-close").addEventListener("click", closeDetail);
  document.getElementById("detail-overlay").addEventListener("click", e => {
    if (e.target === e.currentTarget) closeDetail();
  });
});
