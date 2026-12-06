const messagesDiv = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");

const history = [];

function addMessage(role, text, sources = []) {
  const div = document.createElement("div");
  div.className = "message " + (role === "user" ? "user" : "bot");
  div.textContent = text;

  // Links to the pages the answer was based on, shown under the reply
  if (sources.length > 0) {
    const box = document.createElement("div");
    box.className = "sources";

    const label = document.createElement("div");
    label.textContent = "Sources";
    box.appendChild(label);

    for (const source of sources) {
      const link = document.createElement("a");
      link.href = source.url;
      link.textContent = source.title;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      box.appendChild(link);
    }
    div.appendChild(box);
  }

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
  let sources = [];
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history: history }),
    });
    if (!response.ok) throw new Error("Server error " + response.status);
    const data = await response.json();
    reply = data.answer;
    sources = data.sources || [];
  } catch (error) {
    reply = "Sorry, something went wrong. Please try again.";
  }

  thinking.remove();
  addMessage("bot", reply, sources);

  // History keeps only the text, so the model never sees the source links
  history.push({ role: "user", text: text });
  history.push({ role: "assistant", text: reply });

  sendButton.disabled = false;
  input.focus();
});