const byId = (id) => document.getElementById(id);
let lastQuestion = "";

function setStatus(message, kind = "") {
  const node = byId("uploadStatus");
  if (!node) return;
  node.textContent = message;
  node.className = "inline-status " + kind;
}

function useSuggestion(value) {
  const input = byId("question");
  input.value = value;
  input.focus();
}

function addMessage(role, text, options = {}) {
  const chat = byId("chat");
  const welcome = chat.querySelector(".welcome-state");
  if (welcome) welcome.remove();

  const row = document.createElement("div");
  row.className = "chat-message " + (role === "user" ? "user" : "assistant");
  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.textContent = role === "user" ? "Y" : "✧";

  const body = document.createElement("div");
  body.className = "message-body";
  const label = document.createElement("div");
  label.className = "message-label";
  label.textContent = role === "user" ? "YOU" : "DOCUMIND";

  const bubble = document.createElement("div");
  bubble.className = "message-bubble" + (options.error ? " error" : "");
  bubble.textContent = text;

  body.append(label, bubble);
  row.append(avatar, body);
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
  return bubble;
}

function setBusy(busy) {
  byId("sendButton").disabled = busy;
  byId("sendButton").textContent = busy ? "…" : "↑";
}

async function uploadFiles() {
  const input = byId("pdfFiles");
  const files = Array.from(input.files || []);
  if (!files.length) {
    setStatus("Select one or more PDF, TXT or Markdown files first.", "inline-error");
    return;
  }

  const formData = new FormData();
  files.forEach(file => formData.append("files", file));
  const button = byId("uploadButton");
  button.disabled = true;
  button.textContent = "Indexing documents…";
  setStatus("Uploading files and generating embeddings…");

  try {
    const response = await fetch("/upload", { method: "POST", body: formData });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || data.message || "Upload request failed.");

    updateChunkCounts(data.stats?.chunks ?? 0);
    const added = (data.added || []).map(item => item.filename + " (" + item.chunks + " chunks)");
    const rejected = (data.rejected || []).map(item => item.filename + ": " + item.reason);
    let summary = added.length ? "Indexed: " + added.join(", ") : "No files indexed.";
    if (rejected.length) summary += " Rejected: " + rejected.join(" · ");
    setStatus(summary, added.length ? "" : "inline-error");
    if (added.length) {
      addMessage("assistant", "Your documents have been indexed. Ask a question to retrieve relevant passages.");
    }
    input.value = "";
    byId("selectedFiles").textContent = "No files selected";
  } catch (error) {
    setStatus("Upload failed: " + error.message, "inline-error");
  } finally {
    button.disabled = false;
    button.innerHTML = "<span>＋</span> Add to knowledge base";
  }
}

function updateChunkCounts(count) {
  byId("chunkCount").textContent = count;
  byId("navChunkCount").textContent = count;
}

async function refreshStats() {
  try {
    const response = await fetch("/stats");
    const data = await response.json();
    if (!response.ok || !data.success) throw new Error(data.message || "Could not load index stats.");
    updateChunkCounts(data.stats?.chunks ?? 0);
    setStatus("Index statistics refreshed.");
  } catch (error) {
    setStatus(error.message, "inline-error");
  }
}

async function askQuestion() {
  const input = byId("question");
  const question = input.value.trim();
  if (!question) return;
  lastQuestion = question;
  addMessage("user", question);
  input.value = "";
  setBusy(true);
  const pending = addMessage("assistant", "Searching your knowledge base and preparing a grounded response…");
  pending.classList.add("loading-text");

  try {
    const params = new URLSearchParams({ question, prompt_mode: byId("promptMode").value });
    const response = await fetch("/ask?" + params.toString(), { method: "POST" });
    const data = await response.json();
    pending.classList.remove("loading-text");
    if (!response.ok || !data.success) {
      pending.textContent = data.message || "The question could not be answered.";
      pending.classList.add("error");
      renderSources([]);
      return;
    }
    pending.textContent = data.answer || "No answer was returned.";
    renderSources(data.sources || []);
  } catch (error) {
    pending.classList.remove("loading-text");
    pending.textContent = "Request failed: " + error.message;
    pending.classList.add("error");
  } finally {
    setBusy(false);
    input.focus();
  }
}

function renderSources(sources) {
  const container = byId("sources");
  container.replaceChildren();
  if (!sources.length) {
    container.className = "sources empty-panel";
    const icon = document.createElement("span");
    icon.className = "empty-icon";
    icon.textContent = "⌕";
    const message = document.createElement("span");
    message.textContent = "No retrieved evidence is available for this response.";
    container.append(icon, message);
    return;
  }
  container.className = "sources";
  sources.forEach(source => {
    const card = document.createElement("article");
    card.className = "source-card";
    const head = document.createElement("div");
    head.className = "source-head";
    const name = document.createElement("strong");
    name.className = "source-name";
    name.textContent = source.source || "Unknown source";
    const score = document.createElement("span");
    score.className = "source-meta score";
    score.textContent = "Similarity " + (source.similarity ?? "—");
    head.append(name, score);
    const meta = document.createElement("div");
    meta.className = "source-meta";
    meta.textContent = "Page " + (source.page ?? 1) + " · Chunk " + (source.chunk ?? 0) + " · Distance " + (source.distance ?? "—");
    const text = document.createElement("p");
    text.className = "source-text";
    text.textContent = source.text || "";
    card.append(head, meta, text);
    container.appendChild(card);
  });
}

async function comparePrompts() {
  const question = (byId("question").value.trim() || lastQuestion).trim();
  if (!question) {
    addMessage("assistant", "Enter a question first, then run the prompt comparison.", { error: true });
    byId("question").focus();
    return;
  }
  const container = byId("comparison");
  container.className = "comparison empty-panel";
  container.textContent = "Running three prompt strategies…";
  const button = document.querySelector(".comparison-section .button-outline");
  if (button) button.disabled = true;

  try {
    const params = new URLSearchParams({ question });
    const response = await fetch("/compare?" + params.toString(), { method: "POST" });
    const data = await response.json();
    if (!response.ok || !data.success) throw new Error(data.message || "Comparison failed.");
    container.replaceChildren();
    container.className = "comparison comparison-grid";
    (data.results || []).forEach(result => {
      const card = document.createElement("article");
      card.className = "compare-card";
      const title = document.createElement("h4");
      title.textContent = result.mode || result.key;
      const answer = document.createElement("p");
      answer.textContent = result.answer || "No response.";
      if ((result.answer || "").startsWith("Error:")) answer.classList.add("inline-error");
      card.append(title, answer);
      container.appendChild(card);
    });
    if (!data.results?.length) throw new Error("The model returned no comparison results.");
  } catch (error) {
    container.className = "comparison empty-panel";
    container.textContent = "Comparison unavailable: " + error.message;
  } finally {
    if (button) button.disabled = false;
  }
}

async function clearKnowledge() {
  if (!confirm("Permanently clear all indexed chunks and uploaded files from this local knowledge base?")) return;
  try {
    const response = await fetch("/clear", { method: "DELETE" });
    const data = await response.json();
    if (!response.ok || !data.success) throw new Error(data.message || "Clear operation failed.");
    updateChunkCounts(0);
    setStatus("Knowledge base cleared.");
    renderSources([]);
    const comparison = byId("comparison");
    comparison.className = "comparison empty-panel";
    comparison.textContent = "Run a comparison to see all three strategies side by side.";
    addMessage("assistant", "The knowledge base has been cleared. Upload documents to start a new session.");
  } catch (error) {
    setStatus("Clear failed: " + error.message, "inline-error");
  }
}

function handleKey(event) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    askQuestion();
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const input = byId("pdfFiles");
  input.addEventListener("change", () => {
    const files = Array.from(input.files || []);
    byId("selectedFiles").textContent = files.length
      ? files.map(file => file.name).join(" · ")
      : "No files selected";
  });
  const zone = byId("dropZone");
  ["dragenter", "dragover"].forEach(type => zone.addEventListener(type, event => {
    event.preventDefault();
    zone.classList.add("drag-over");
  }));
  ["dragleave", "drop"].forEach(type => zone.addEventListener(type, event => {
    event.preventDefault();
    zone.classList.remove("drag-over");
  }));
  zone.addEventListener("drop", event => {
    if (event.dataTransfer?.files?.length) {
      input.files = event.dataTransfer.files;
      input.dispatchEvent(new Event("change"));
    }
  });
});