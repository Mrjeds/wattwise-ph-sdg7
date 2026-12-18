// The browser sends messages to Python. Keep API keys on the server.
const form = document.querySelector("#chat");
const input = document.querySelector("#message");
const messages = document.querySelector("#messages");
const status = document.querySelector("#status");
const reset = document.querySelector("#reset");
const send = document.querySelector("#send");
const attach = document.querySelector("#attach");
const imageInput = document.querySelector("#image-input");
const imagePreview = document.querySelector("#image-preview");
const previewImg = document.querySelector("#preview-img");
const previewName = document.querySelector("#preview-name");
const removeImage = document.querySelector("#remove-image");
const chips = document.querySelectorAll(".chip");

let pendingImageDataUrl = "";

function setBusy(busy) {
  reset.disabled = busy;
  send.disabled = busy;
  imageInput.disabled = busy;
  attach.classList.toggle("disabled", busy);
  for (const chip of chips) chip.disabled = busy;
}

function clearAttachment() {
  pendingImageDataUrl = "";
  imageInput.value = "";
  previewImg.removeAttribute("src");
  previewName.textContent = "";
  imagePreview.hidden = true;
}

function scrollToBottom() {
  messages.scrollTop = messages.scrollHeight;
}

function escapeHtml(text) {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function formatInlineMarkdown(escaped) {
  return escaped
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/(^|\s)\*([^*\n]+)\*/g, "$1<em>$2</em>");
}

function renderSafeReplyHtml(text) {
  const lines = escapeHtml(text).split(/\r?\n/);
  const parts = [];
  let inList = false;

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      if (inList) {
        parts.push("</ul>");
        inList = false;
      }
      continue;
    }

    const headingMatch = line.match(/^#{1,4}\s+(.+)$/);
    const bulletMatch = line.match(/^[-*•]\s+(.+)$/);

    if (headingMatch) {
      if (inList) {
        parts.push("</ul>");
        inList = false;
      }
      parts.push(`<div class="reply-heading">${formatInlineMarkdown(headingMatch[1])}</div>`);
    } else if (bulletMatch) {
      if (!inList) {
        parts.push("<ul>");
        inList = true;
      }
      parts.push(`<li>${formatInlineMarkdown(bulletMatch[1])}</li>`);
    } else {
      if (inList) {
        parts.push("</ul>");
        inList = false;
      }
      parts.push(`<p>${formatInlineMarkdown(line)}</p>`);
    }
  }

  if (inList) parts.push("</ul>");
  return parts.join("") || "<p></p>";
}

function createMessageElement(role, text, imageUrl = "") {
  const row = document.createElement("article");
  row.className = `msg ${role}`;

  const label = document.createElement("span");
  label.className = "msg-role";
  label.textContent = role === "user" ? "You" : "WattWise PH";
  row.append(label);

  if (imageUrl) {
    const img = document.createElement("img");
    img.className = "msg-thumb";
    img.src = imageUrl;
    img.alt = "Uploaded appliance label";
    row.append(img);
  }

  const body = document.createElement("div");
  body.className = "msg-body";
  if (role === "assistant") {
    body.innerHTML = renderSafeReplyHtml(text);
  } else {
    // Plain text keeps user text from becoming executable HTML.
    body.textContent = text;
  }

  row.append(body);
  messages.append(row);
  scrollToBottom();
  return body;
}

function addTypingIndicator() {
  const row = document.createElement("article");
  row.className = "msg assistant";
  row.id = "typing-indicator";

  const label = document.createElement("span");
  label.className = "msg-role";
  label.textContent = "WattWise PH";

  const dots = document.createElement("div");
  dots.className = "typing-dots";
  dots.setAttribute("aria-label", "WattWise PH is typing");
  dots.innerHTML = "<span></span><span></span><span></span>";

  row.append(label, dots);
  messages.append(row);
  scrollToBottom();
  return row;
}

function typeOutText(element, fullText) {
  return new Promise((resolve) => {
    const step = fullText.length > 400 ? 8 : 4;
    let index = 0;
    function tick() {
      index = Math.min(index + step, fullText.length);
      element.innerHTML = renderSafeReplyHtml(fullText.slice(0, index));
      scrollToBottom();
      if (index < fullText.length) {
        requestAnimationFrame(tick);
      } else {
        resolve();
      }
    }
    requestAnimationFrame(tick);
  });
}

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error("Could not read that image."));
    reader.onload = () => resolve(String(reader.result || ""));
    reader.readAsDataURL(file);
  });
}

function compressImageFile(file) {
  return readFileAsDataUrl(file).then((dataUrl) => new Promise((resolve) => {
    const img = new Image();
    img.onerror = () => resolve(dataUrl);
    img.onload = () => {
      try {
        const maxDim = 1024;
        const scale = Math.min(1, maxDim / Math.max(img.width, img.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.max(1, Math.round(img.width * scale));
        canvas.height = Math.max(1, Math.round(img.height * scale));
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        resolve(canvas.toDataURL("image/jpeg", 0.85));
      } catch {
        resolve(dataUrl);
      }
    };
    img.src = dataUrl;
  }));
}

async function request(path, body) {
  const options = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok) {
    throw new Error(typeof result.detail === "string" ? result.detail : "Check the request and try again.");
  }
  return result;
}

async function sendMessage(message) {
  if (!message || send.disabled) return;
  const imageDataUrl = pendingImageDataUrl;
  setBusy(true);
  createMessageElement("user", message, imageDataUrl);
  input.value = "";
  input.style.height = "auto";
  clearAttachment();
  status.textContent = "WattWise PH is thinking…";
  const indicator = addTypingIndicator();

  try {
    const result = await request("/api/chat", {
      message,
      image_data_url: imageDataUrl,
    });
    indicator.remove();
    const bodyEl = createMessageElement("assistant", "");
    await typeOutText(bodyEl, result.answer);
    status.textContent = result.tools.length
      ? "Tools used: " + result.tools.join(", ")
      : "Reply received.";
  } catch (error) {
    indicator.remove();
    status.textContent = error.message;
  } finally {
    setBusy(false);
    input.focus();
  }
}

async function attachImageFile(file) {
  if (!file || (file.type && !file.type.startsWith("image/"))) {
    status.textContent = "Please choose an image file (PNG, JPG, WebP).";
    return;
  }
  try {
    pendingImageDataUrl = await compressImageFile(file);
    previewImg.src = pendingImageDataUrl;
    previewName.textContent = file.name || "Pasted image";
    imagePreview.hidden = false;
    status.textContent = "Photo attached. Type your question and press Send.";
    input.focus();
  } catch (error) {
    clearAttachment();
    status.textContent = error.message;
  }
}

imageInput.addEventListener("change", async () => {
  const file = imageInput.files && imageInput.files[0];
  if (file) await attachImageFile(file);
});

input.addEventListener("paste", async (event) => {
  const items = event.clipboardData && event.clipboardData.items;
  if (!items) return;
  for (const item of items) {
    if (item.type.startsWith("image/")) {
      event.preventDefault();
      const file = item.getAsFile();
      if (file) await attachImageFile(file);
      return;
    }
  }
});

form.addEventListener("dragover", (event) => {
  event.preventDefault();
  form.classList.add("drag-over");
});

form.addEventListener("dragleave", () => {
  form.classList.remove("drag-over");
});

form.addEventListener("drop", async (event) => {
  event.preventDefault();
  form.classList.remove("drag-over");
  const file = event.dataTransfer && event.dataTransfer.files && event.dataTransfer.files[0];
  if (file) await attachImageFile(file);
});

removeImage.addEventListener("click", clearAttachment);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  await sendMessage(input.value.trim());
});

input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 112) + "px";
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

for (const chip of chips) {
  chip.addEventListener("click", async () => {
    const prompt = chip.dataset.prompt || "";
    if (prompt) await sendMessage(prompt);
  });
}

reset.addEventListener("click", async () => {
  setBusy(true);
  try {
    await request("/api/reset", {});
    messages.replaceChildren();
    input.value = "";
    input.style.height = "auto";
    clearAttachment();
    status.textContent = "New conversation started.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    setBusy(false);
    input.focus();
  }
});

setBusy(true);
request("/api/session").then((session) => {
  for (const message of session.messages) createMessageElement(message.role, message.content);
  status.textContent = session.configured ? "Ready" : "Add your project prompt and API key to begin.";
  setBusy(false);
}).catch((error) => {
  status.textContent = error.message + " Refresh the page to reconnect.";
});
