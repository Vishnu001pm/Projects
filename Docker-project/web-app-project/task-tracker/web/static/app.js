const form = document.getElementById("task-form");
const input = document.getElementById("task-input");
const list = document.getElementById("task-list");
const empty = document.getElementById("empty");
const message = document.getElementById("message");
const dot = document.getElementById("status-dot");
const statusText = document.getElementById("status-text");

function showError(text) {
  message.textContent = text;
  message.hidden = false;
}

function clearError() {
  message.hidden = true;
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let reason = "Request failed (" + res.status + ")";
    try { reason = (await res.json()).error || reason; } catch (_) {}
    throw new Error(reason);
  }
  return res.status === 204 ? null : res.json();
}

function render(tasks) {
  list.replaceChildren();
  empty.hidden = tasks.length > 0;

  for (const task of tasks) {
    const li = document.createElement("li");
    if (task.done) li.classList.add("done");

    const box = document.createElement("input");
    box.type = "checkbox";
    box.checked = task.done;
    box.addEventListener("change", () => toggle(task.id, box.checked));

    const title = document.createElement("span");
    title.textContent = task.title;

    const del = document.createElement("button");
    del.className = "del";
    del.textContent = "Delete";
    del.addEventListener("click", () => remove(task.id));

    li.append(box, title, del);
    list.append(li);
  }
}

async function load() {
  try {
    render(await api("/api/tasks"));
    clearError();
  } catch (err) {
    showError("Could not load tasks: " + err.message);
  }
}

async function toggle(id, done) {
  try {
    await api("/api/tasks/" + id, { method: "PATCH", body: JSON.stringify({ done }) });
    await load();
  } catch (err) {
    showError(err.message);
  }
}

async function remove(id) {
  try {
    await api("/api/tasks/" + id, { method: "DELETE" });
    await load();
  } catch (err) {
    showError(err.message);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = input.value.trim();
  if (!title) return;
  try {
    await api("/api/tasks", { method: "POST", body: JSON.stringify({ title }) });
    input.value = "";
    await load();
  } catch (err) {
    showError(err.message);
  }
});

async function checkHealth() {
  try {
    const res = await fetch("/health");
    const ok = res.ok;
    dot.className = "dot " + (ok ? "up" : "down");
    statusText.textContent = ok ? "app and database healthy" : "database unreachable";
  } catch (_) {
    dot.className = "dot down";
    statusText.textContent = "app unreachable";
  }
}

load();
checkHealth();
setInterval(checkHealth, 10000);
