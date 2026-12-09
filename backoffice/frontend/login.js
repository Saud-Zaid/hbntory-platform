const API_URL = "http://localhost:8000";

const form = document.getElementById("login-form");
const errorText = document.getElementById("error");
const button = document.getElementById("login-btn");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorText.textContent = "";
  button.disabled = true;

  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  try {
    const response = await fetch(API_URL + "/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });

    if (!response.ok) {
      errorText.textContent = "Wrong username or password";
      return;
    }

    const data = await response.json();

    // Save what the other pages need
    localStorage.setItem("token", data.access_token);
    localStorage.setItem("username", username);
    localStorage.setItem("role", data.role);
    localStorage.setItem("branch", data.branch_name);

    // Admin → admin page, employee → stock page
    if (data.role === "admin") {
      window.location.href = "admin.html";
    } else {
      window.location.href = "stock.html";
    }
  } catch (err) {
    console.error(err);
    errorText.textContent = "Cannot reach the server. Try again.";
  } finally {
    button.disabled = false;
  }
});

const passwordInput = document.getElementById("password");
const toggleButton = document.getElementById("toggle-password");

toggleButton.addEventListener("click", () => {
  if (passwordInput.type === "password") {
    passwordInput.type = "text";
    toggleButton.textContent = "Hide";
  } else {
    passwordInput.type = "password";
    toggleButton.textContent = "Show";
  }
});