const messagesDiv = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");

const history = [];

function addMessage(role, text) {
  const div = document.createElement("div");
  div.className = "message " + (role === "user" ? "user" : "bot");
  div.textContent = text;
  messagesDiv.appendChild(div);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
  return div;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const text = input.value.trim();
  if (!text) return;

  addMessage("user", text);
  input.value = "";
  sendButton.disabled = true;

  const thinking = addMessage("bot", "...");
  thinking.classList.add("thinking");

  let reply;
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history: history }),
    });
    if (!response.ok) throw new Error("Server error " + response.status);
    reply = (await response.json()).answer;
  } catch (error) {
    reply = "Sorry, something went wrong. Please try again.";
  }

  thinking.remove();
  addMessage("bot", reply);

  history.push({ role: "user", text: text });
  history.push({ role: "assistant", text: reply });

  sendButton.disabled = false;
  input.focus();
});