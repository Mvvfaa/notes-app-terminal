// Frontend logic: every piece of data comes from the backend API.
const $ = (id) => document.getElementById(id);
const page = document.body.dataset.page;

async function api(path, method = "GET", body) {
  const response = await fetch("/api" + path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json();
  if (response.status === 401 && page !== "login") location.href = "index.html";
  return { ok: response.ok, data };
}

function showMessage(text, type) {
  const box = document.createElement("div");
  box.className = "flash flash-" + type;
  box.textContent = text;
  $("flash-message").replaceChildren(box);
}

function addCell(row, text) {
  const cell = row.insertCell();
  cell.textContent = text; // textContent keeps user input from running as HTML
  return cell;
}

async function loadNotes() {
  const { ok, data } = await api("/notes");
  if (!ok) return;
  const isNotesPage = page === "notes";
  const table = $(isNotesPage ? "notes-table" : "recent-notes-table");
  const body = table.tBodies[0];
  body.replaceChildren();
  const list = isNotesPage ? data.notes : data.notes.slice(0, 5);

  for (const note of list) {
    const row = body.insertRow();
    [note.title, note.category, note.content, note.created].forEach((v) => addCell(row, v));
    if (isNotesPage) {
      const button = document.createElement("button");
      button.textContent = "Delete";
      button.className = "button button-danger delete-btn";
      button.onclick = async () => {
        await api("/notes/" + note.id, "DELETE");
        showMessage("Note deleted.", "success");
        loadNotes();
      };
      row.insertCell().appendChild(button);
    }
  }
  if (!isNotesPage) {
    $("total-notes").textContent = data.notes.length;
    $("server-name").textContent = data.server;
  }
}

if (page === "login") {
  $("login-form").onsubmit = async (event) => {
    event.preventDefault();
    const { ok, data } = await api("/login", "POST", {
      username: $("username").value,
      password: $("password").value,
    });
    if (ok) {
      location.href = "dashboard.html";
    } else {
      $("login-error").textContent = data.error;
      $("login-error").hidden = false;
    }
  };
} else {
  $("nav-logout").onclick = async (event) => {
    event.preventDefault();
    await api("/logout", "POST");
    location.href = "index.html";
  };
  loadNotes();
}

if (page === "notes") {
  $("note-form").onsubmit = async (event) => {
    event.preventDefault();
    const { ok, data } = await api("/notes", "POST", {
      title: $("note-title").value,
      category: $("note-category").value,
      content: $("note-content").value,
    });
    showMessage(ok ? data.message : data.error, ok ? "success" : "error");
    if (ok) {
      event.target.reset();
      loadNotes();
    }
  };
}
