const API_URL = "http://localhost:8000";

// The token saved by the login page. No token = not logged in.
const token = localStorage.getItem("token");
if (!token) {
  window.location.href = "login.html";
}

// Show who is logged in
const username = localStorage.getItem("username");
const branch = localStorage.getItem("branch");
document.getElementById("user-info").textContent =
  "Branch: " + branch + "  |  Logged in as: " + username;

let stock = [];

const tableBody = document.getElementById("stock-table");

function showStock(list) {
  tableBody.innerHTML = "";

  if (list.length === 0) {
    tableBody.innerHTML = `<tr><td colspan="5">No products in stock.</td></tr>`;
    return;
  }

  for (const item of list) {
    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${item.product_id}</td>
      <td>${item.product_name}</td>
      <td>$${item.price}</td>
      <td class="${item.quantity === 0 ? "qty-zero" : "qty"}">${item.quantity}</td>
      <td class="actions-col">
        <button class="btn-outline btn-small">+ Add</button>
        <button class="btn-outline btn-small">− Remove</button>
      </td>
    `;

    tableBody.appendChild(row);
  }
}

const searchInput = document.getElementById("search");
const sortSelect = document.getElementById("sort");

function updateTable() {
  const text = searchInput.value.toLowerCase();
  let list = stock.filter((item) =>
    item.product_name.toLowerCase().includes(text)
  );

  const sort = sortSelect.value;
  if (sort === "qty-high")   list.sort((a, b) => b.quantity - a.quantity);
  if (sort === "qty-low")    list.sort((a, b) => a.quantity - b.quantity);
  if (sort === "price-high") list.sort((a, b) => b.price - a.price);
  if (sort === "price-low")  list.sort((a, b) => a.price - b.price);

  showStock(list);
}

searchInput.addEventListener("input", updateTable);
sortSelect.addEventListener("change", updateTable);

async function loadStock() {
  tableBody.innerHTML = `<tr><td colspan="5">Loading...</td></tr>`;

  try {
    const response = await fetch(API_URL + "/stock", {
      headers: { "Authorization": "Bearer " + token },
    });

    // Token expired → back to login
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

loadStock();

document.getElementById("logout-btn").addEventListener("click", () => {
  localStorage.clear();
  window.location.href = "login.html";
});