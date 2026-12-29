const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const messages = document.querySelector("#messages");
const button = form.querySelector("button");

function appendMessage(text, role) {
  const paragraph = document.createElement("p");
  paragraph.className = "message " + role;
  paragraph.textContent = text;
  messages.appendChild(paragraph);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message || button.disabled) return;
  appendMessage(message, "user");
  button.disabled = true;
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, profession: "product_manager" }),
      signal: AbortSignal.timeout(90000)
    });
    if (!response.ok) throw new Error("Сервис недоступен. Проверьте запуск Spring API и FastAPI.");
    const result = await response.json();
    document.querySelector(".notice").textContent = result.ai_connected ? "ИИ подключён: Groq / " + result.model + ". Инструмент: " + result.tool.name : "Резервный режим, без ИИ. " + result.fallback_reason;
    appendMessage(result.answer, "assistant");
  } catch (error) {
    appendMessage(error.name === "TimeoutError" ? "Время ожидания истекло." : error.message, "error");
  } finally {
    button.disabled = false;
  }
});
