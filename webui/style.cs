:root {
  --bg: #0f1115;
  --bot-bubble: #23262d;
  --user-bubble: #2b6cff;
  --text: #e8e8e8;
  --input-bg: #1a1d23;
}
 
* {
  box-sizing: border-box;
}
 
body {
  margin: 0;
  height: 100dvh;
  display: flex;
  flex-direction: column;
  background: var(--bg);
  color: var(--text);
  font-family: system-ui, sans-serif;
  font-size: 16px;
}
 
/* Message list: fills the screen and scrolls */
#messages {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  max-width: 700px;
  width: 100%;
  margin: 0 auto;
}
 
.message {
  max-width: 80%;
  padding: 10px 14px;
  border-radius: 16px;
  line-height: 1.4;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
 
.message.user {
  align-self: flex-end;
  background: var(--user-bubble);
  border-bottom-right-radius: 4px;
}
 
.message.bot {
  align-self: flex-start;
  background: var(--bot-bubble);
  border-bottom-left-radius: 4px;
}
 
.message.thinking {
  opacity: 0.6;
}
 
/* Input row: pinned to the bottom */
#chat-form {
  display: flex;
  gap: 8px;
  padding: 12px 16px;
  max-width: 700px;
  width: 100%;
  margin: 0 auto;
}
 
#message-input {
  flex: 1;
  padding: 10px 14px;
  border: 1px solid #333843;
  border-radius: 20px;
  background: var(--input-bg);
  color: var(--text);
  font-size: 16px;
}
 
#message-input:focus {
  outline: none;
  border-color: var(--user-bubble);
}
 
#send-button {
  padding: 10px 18px;
  border: none;
  border-radius: 20px;
  background: var(--user-bubble);
  color: white;
  font-size: 16px;
  cursor: pointer;
}
 
#send-button:disabled {
  opacity: 0.5;
  cursor: default;
}
 