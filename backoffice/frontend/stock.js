const API_URL = "http://localhost:8000";

const token = localStorage.getItem("token");
const role = localStorage.getItem("role");

if (!token) {
  window.location.href = "login.html";
}
if (role === "admin") {
  window.location.href = "admin.html";
}

document.getElementById("user-info").textContent =
  "Branch: " + localStorage.getItem("branch") +
  "  |  Logged in as: " + localStorage.getItem("username");

let stock = [];

const tableBody = document.getElementById("stock-table");
const searchInput = document.getElementById("search");
const sortSelect = document.getElementById("sort");

function showStock(list) {
  tableBody.innerHTML = "";

  if (list.length === 0) {
    tableBody.innerHTML = `<tr><td colspan="5">No products in stock.</td></tr>`;
    return;
  }

  for (const item of list) {
    let qtyClass = "qty";
    if (item.quantity === 0) {
      qtyClass = "qty-zero";
    }

    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${item.product_id}</td>
      <td>${item.product_name}</td>
      <td>$${item.price}</td>
      <td class="${qtyClass}">${item.quantity}</td>
      <td class="actions-col">
        <button class="btn-outline btn-small add-btn">+ Add</button>
        <button class="btn-outline btn-small remove-btn">− Remove</button>
      </td>
    `;

    row.querySelector(".add-btn").addEventListener("click", () => openAddModal(item));
    row.querySelector(".remove-btn").addEventListener("click", () => openRemoveModal(item));

    tableBody.appendChild(row);
  }
}

function updateTable() {
  const text = searchInput.value.toLowerCase();
  const list = [];

  for (const item of stock) {
    if (item.product_name.toLowerCase().includes(text)) {
      list.push(item);
    }
  }

  const sort = sortSelect.value;
  if (sort === "qty-high") {
    list.sort((a, b) => b.quantity - a.quantity);
  }
  if (sort === "qty-low") {
    list.sort((a, b) => a.quantity - b.quantity);
  }
  if (sort === "price-high") {
    list.sort((a, b) => b.price - a.price);
  }
  if (sort === "price-low") {
    list.sort((a, b) => a.price - b.price);
  }

  showStock(list);
}

searchInput.addEventListener("input", updateTable);
sortSelect.addEventListener("change", updateTable);

async function loadStock() {
  try {
    const response = await fetch(API_URL + "/stock", {
      headers: { "Authorization": "Bearer " + token },
    });

    if (response.status === 401) {
      localStorage.clear();
      window.location.href = "login.html";
      return;
    }

    if (!response.ok) {
      tableBody.innerHTML = `<tr><td colspan="5">Could not load stock. Try again.</td></tr>`;
      return;
    }

    stock = await response.json();
    updateTable();
  } catch (err) {
    console.error(err);
    tableBody.innerHTML = `<tr><td colspan="5">Cannot reach the server.</td></tr>`;
  }
}

async function start() {
  tableBody.innerHTML = `<tr><td colspan="5">Loading...</td></tr>`;
  await loadStock();
}

start();

const modal = document.getElementById("stock-modal");
const modalTitle = document.getElementById("stock-modal-title");
const modalProduct = document.getElementById("stock-modal-product");
const modalQty = document.getElementById("stock-modal-qty");
const modalError = document.getElementById("stock-modal-error");
const saveStockBtn = document.getElementById("save-stock-btn");

let modalAction = "";
let modalItem = null;

function openAddModal(item) {
  modalAction = "add";
  modalItem = item;

  modalTitle.textContent = "Add stock";
  saveStockBtn.textContent = "Add stock";
  modalProduct.value = item.product_name + "  (in stock: " + item.quantity + ")";
  modalQty.value = "";
  modalError.textContent = "";

  modal.classList.add("open");
}

function openRemoveModal(item) {
  modalAction = "remove";
  modalItem = item;

  modalTitle.textContent = "Remove stock";
  saveStockBtn.textContent = "Remove stock";
  modalProduct.value = item.product_name + "  (in stock: " + item.quantity + ")";
  modalQty.value = "";
  modalError.textContent = "";

  modal.classList.add("open");
}

document.getElementById("cancel-stock-btn").addEventListener("click", () => {
  modal.classList.remove("open");
});

async function changeStock(action, productId, quantity) {
  return fetch(API_URL + "/stock/" + action, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token,
    },
    body: JSON.stringify({ product_id: productId, quantity: quantity }),
  });
}

saveStockBtn.addEventListener("click", async () => {
  const quantity = Number(modalQty.value);

  if (!Number.isInteger(quantity) || quantity <= 0) {
    modalError.textContent = "Enter a whole number greater than 0.";
    return;
  }

  saveStockBtn.disabled = true;

  try {
    const response = await changeStock(modalAction, modalItem.product_id, quantity);
    const data = await response.json();

    if (!response.ok) {
      modalError.textContent = data.detail;
      return;
    }

    let message = quantity + " units of " + modalItem.product_name + " added.";
    if (modalAction === "remove") {
      message = quantity + " units of " + modalItem.product_name + " removed.";
    }

    modal.classList.remove("open");
    showToast(message);
    loadStock();
  } catch (err) {
    console.error(err);
    modalError.textContent = "Cannot reach the server.";
  } finally {
    saveStockBtn.disabled = false;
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