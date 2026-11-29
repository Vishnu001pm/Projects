const form = document.getElementById("entry-form");
const input = document.getElementById("name-input");
const list = document.getElementById("entry-list");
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

function render(entries) {
  list.replaceChildren();
  empty.hidden = entries.length > 0;

  for (const entry of entries) {
    const li = document.createElement("li");

    const name = document.createElement("span");
    name.textContent = entry.name;

    const date = document.createElement("span");
    date.className = "date";
    date.textContent = new Date(entry.created_at).toLocaleString();

    const del = document.createElement("button");
    del.className = "del";
    del.textContent = "Delete";
    del.addEventListener("click", () => remove(entry.id));

    li.append(name, date, del);
    list.append(li);
  }
}

async function load() {
  try {
    render(await api("/api/entries"));
    clearError();
  } catch (err) {
    showError("Could not load entries: " + err.message);
  }
}

async function remove(id) {
  try {
    await api("/api/entries/" + id, { method: "DELETE" });
    await load();
  } catch (err) {
    showError(err.message);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const name = input.value.trim();
  if (!name) return;
  try {
    await api("/api/entries", { method: "POST", body: JSON.stringify({ name }) });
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
