const API_URL = "http://localhost:8000";

const token = localStorage.getItem("token");
const role = localStorage.getItem("role");

if (!token) {
  window.location.href = "login.html";
}
if (role !== "admin") {
  window.location.href = "stock.html";
}

document.getElementById("user-info").textContent =
  "Logged in as: " + localStorage.getItem("username");

let branches = [];
let users = [];

const tableBody = document.getElementById("users-table");
const searchInput = document.getElementById("search");
const branchSelect = document.getElementById("user-branch");

function branchName(id) {
  for (const branch of branches) {
    if (branch.id === id) {
      return branch.name;
    }
  }
  return "—";
}

async function loadBranches() {
  const response = await fetch(API_URL + "/branches", {
    headers: { "Authorization": "Bearer " + token },
  });
  branches = await response.json();

  branchSelect.innerHTML = `<option value="">Select a branch...</option>`;
  for (const branch of branches) {
    branchSelect.innerHTML += `<option value="${branch.id}">${branch.name}</option>`;
  }
}

function showUsers(list) {
  tableBody.innerHTML = "";

  if (list.length === 0) {
    tableBody.innerHTML = `<tr><td colspan="3">No employees found.</td></tr>`;
    return;
  }

  for (const user of list) {
    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${user.username}</td>
      <td>${branchName(user.branch_id)}</td>
      <td class="actions-col">
        <button class="btn-outline btn-small edit-btn">Edit</button>
        <button class="btn-outline btn-small delete-btn">Delete</button>
      </td>
    `;

    row.querySelector(".edit-btn").addEventListener("click", () => openEditModal(user));
    row.querySelector(".delete-btn").addEventListener("click", () => openDeleteModal(user));

    tableBody.appendChild(row);
  }
}

function updateTable() {
  const text = searchInput.value.toLowerCase();
  const list = [];

  for (const user of users) {
    if (user.username.toLowerCase().includes(text)) {
      list.push(user);
    }
  }

  showUsers(list);
}

searchInput.addEventListener("input", updateTable);

async function loadUsers() {
  try {
    const response = await fetch(API_URL + "/users", {
      headers: { "Authorization": "Bearer " + token },
    });

    if (response.status === 401) {
      localStorage.clear();
      window.location.href = "login.html";
      return;
    }

    if (!response.ok) {
      tableBody.innerHTML = `<tr><td colspan="3">Could not load users. Try again.</td></tr>`;
      return;
    }

    const allUsers = await response.json();

    users = [];
    for (const user of allUsers) {
      if (user.role !== "admin" && user.is_active) {
        users.push(user);
      }
    }

    updateTable();
  } catch (err) {
    console.error(err);
    tableBody.innerHTML = `<tr><td colspan="3">Cannot reach the server.</td></tr>`;
  }
}

async function start() {
  tableBody.innerHTML = `<tr><td colspan="3">Loading...</td></tr>`;
  await loadBranches();
  await loadUsers();
}

start();

const userModal = document.getElementById("user-modal");
const userModalTitle = document.getElementById("user-modal-title");
const usernameInput = document.getElementById("user-username");
const passwordInput = document.getElementById("user-password");
const passwordLabel = document.getElementById("user-password-label");
const userModalError = document.getElementById("user-modal-error");
const saveUserBtn = document.getElementById("save-user-btn");

let editingUser = null;

function openCreateModal() {
  editingUser = null;

  userModalTitle.textContent = "Create employee";
  usernameInput.value = "";
  usernameInput.disabled = false;
  passwordLabel.textContent = "Password";
  passwordInput.placeholder = "Password";
  passwordInput.value = "";
  branchSelect.value = "";
  saveUserBtn.textContent = "Create";
  userModalError.textContent = "";

  userModal.classList.add("open");
}

function openEditModal(user) {
  editingUser = user;

  userModalTitle.textContent = "Edit employee: " + user.username;
  usernameInput.value = user.username;
  usernameInput.disabled = true;
  passwordLabel.textContent = "New password";
  passwordInput.placeholder = "Leave empty to keep current password";
  passwordInput.value = "";
  branchSelect.value = user.branch_id;
  saveUserBtn.textContent = "Save changes";
  userModalError.textContent = "";

  userModal.classList.add("open");
}

document.getElementById("create-btn").addEventListener("click", openCreateModal);

document.getElementById("cancel-user-btn").addEventListener("click", () => {
  userModal.classList.remove("open");
});

async function createUser(username, password, branchId) {
  return fetch(API_URL + "/users", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token,
    },
    body: JSON.stringify({ username: username, password: password, branch_id: branchId }),
  });
}

async function updateUser(id, changes) {
  return fetch(API_URL + "/users/" + id, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token,
    },
    body: JSON.stringify(changes),
  });
}

saveUserBtn.addEventListener("click", async () => {
  const username = usernameInput.value.trim().toLowerCase();
  const password = passwordInput.value;
  const branchId = Number(branchSelect.value);

  if (editingUser === null && (username === "" || password === "")) {
    userModalError.textContent = "Username and password are required.";
    return;
  }
  if (branchId === 0) {
    userModalError.textContent = "Select a branch.";
    return;
  }

  saveUserBtn.disabled = true;

  try {
    let response;
    let message;

    if (editingUser === null) {
      response = await createUser(username, password, branchId);
      message = 'Employee "' + username + '" created.';
    } else {
      const changes = { branch_id: branchId };
      if (password !== "") {
        changes.password = password;
      }
      response = await updateUser(editingUser.id, changes);
      message = 'Employee "' + editingUser.username + '" updated.';
    }

    const data = await response.json();

    if (!response.ok) {
      userModalError.textContent = data.detail;
      return;
    }

    userModal.classList.remove("open");
    showToast(message);
    loadUsers();
  } catch (err) {
    console.error(err);
    userModalError.textContent = "Cannot reach the server.";
  } finally {
    saveUserBtn.disabled = false;
  }
});

const deleteModal = document.getElementById("delete-modal");
const deleteModalError = document.getElementById("delete-modal-error");
const confirmDeleteBtn = document.getElementById("confirm-delete-btn");

let deletingUser = null;

function openDeleteModal(user) {
  deletingUser = user;
  document.getElementById("delete-modal-title").textContent =
    'Delete employee "' + user.username + '"?';
  deleteModalError.textContent = "";
  deleteModal.classList.add("open");
}

document.getElementById("cancel-delete-btn").addEventListener("click", () => {
  deleteModal.classList.remove("open");
});

confirmDeleteBtn.addEventListener("click", async () => {
  confirmDeleteBtn.disabled = true;

  try {
    const response = await updateUser(deletingUser.id, { is_active: false });
    const data = await response.json();

    if (!response.ok) {
      deleteModalError.textContent = data.detail;
      return;
    }

    deleteModal.classList.remove("open");
    showToast('Employee "' + deletingUser.username + '" deleted.');
    loadUsers();
  } catch (err) {
    console.error(err);
    deleteModalError.textContent = "Cannot reach the server.";
  } finally {
    confirmDeleteBtn.disabled = false;
  }
});

function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 3000);
}

document.getElementById("logout-btn").addEventListener("click", () => {
  localStorage.clear();
  window.location.href = "login.html";
});