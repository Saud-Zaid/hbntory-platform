const AI_URL = "http://localhost:8002";

const form = document.getElementById("chat-form");
const questionInput = document.getElementById("question");
const sendBtn = document.getElementById("send-btn");
const messages = document.getElementById("messages");

function addMessage(text, type) {
  const bubble = document.createElement("div");
  bubble.className = "message message-" + type;
  bubble.textContent = text.replaceAll("**", "");

  messages.appendChild(bubble);
  window.scrollTo(0, document.body.scrollHeight);
  return bubble;
}

async function askQuestion(question) {
  return fetch(AI_URL + "/api/v1/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: question }),
  });
}

async function send(question) {
  if (question === "") {
    return;
  }

  addMessage(question, "user");
  questionInput.value = "";
  questionInput.disabled = true;
  sendBtn.disabled = true;

  const thinking = addMessage("Thinking...", "thinking");

  try {
    const response = await askQuestion(question);
    const data = await response.json();

    thinking.remove();

    if (!response.ok) {
      addMessage(data.detail, "error");
      return;
    }

    addMessage(data.answer, "answer");
  } catch (err) {
    console.error(err);
    thinking.remove();
    addMessage("Cannot reach the service. Please try again.", "error");
  } finally {
    questionInput.disabled = false;
    sendBtn.disabled = false;
    questionInput.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  send(questionInput.value.trim());
});

for (const button of document.querySelectorAll(".example-btn")) {
  button.addEventListener("click", () => send(button.textContent));
}