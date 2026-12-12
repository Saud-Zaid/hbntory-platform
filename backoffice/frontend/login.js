const API_URL = "http://localhost:8000";

const form = document.getElementById("login-form");
const errorText = document.getElementById("error");
const button = document.getElementById("login-btn");
const passwordInput = document.getElementById("password");
const toggleButton = document.getElementById("toggle-password");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorText.textContent = "";
  button.disabled = true;

  const username = document.getElementById("username").value.trim().toLowerCase() ;
  const password = passwordInput.value;

  try {
    const response = await fetch(API_URL + "/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: username, password: password }),
    });

    if (!response.ok) {
      errorText.textContent = "Wrong username or password";
      return;
    }

    const data = await response.json();

    localStorage.setItem("token", data.access_token);
    localStorage.setItem("username", username);
    localStorage.setItem("role", data.role);
    localStorage.setItem("branch", data.branch_name);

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

toggleButton.addEventListener("click", () => {
  if (passwordInput.type === "password") {
    passwordInput.type = "text";
    toggleButton.textContent = "Hide";
  } else {
    passwordInput.type = "password";
    toggleButton.textContent = "Show";
  }
});