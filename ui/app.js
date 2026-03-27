const state = {
  archive: null,
};

const outputDisplay = document.getElementById("outputDisplay");
const timelineDisplay = document.getElementById("timelineDisplay");
const memoryResults = document.getElementById("memoryResults");

function selectedModel() {
  return document.getElementById("modelSelect").value;
}

function setOutput(data) {
  outputDisplay.textContent = JSON.stringify(data, null, 2);
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorPayload = await response.json().catch(() => ({}));
    throw new Error(errorPayload.detail || "Request failed");
  }
  return response.json();
}

async function refreshTimeline() {
  const response = await fetch("/api/memory/timeline");
  const data = await response.json();
  timelineDisplay.innerHTML = "";

  if (!data.recent?.length) {
    timelineDisplay.innerHTML = "<p class='empty-state'>No timeline entries yet.</p>";
    return;
  }

  data.recent.forEach((item) => {
    const card = document.createElement("article");
    card.className = "list-card";
    card.innerHTML = `
      <strong>${item.title}</strong>
      <p>${item.summary || "No summary available."}</p>
      <small>${item.timestamp}</small>
      <small>Topics: ${(item.topics || []).join(", ") || "none"}</small>
    `;
    timelineDisplay.appendChild(card);
  });
}

async function searchMemory() {
  const query = document.getElementById("memoryQuery").value.trim();
  if (!query) {
    memoryResults.innerHTML = "<p class='empty-state'>Enter a query to search memory.</p>";
    return;
  }

  const data = await postJson("/api/memory/search", { query, limit: 5 });
  memoryResults.innerHTML = "";

  if (!data.matches?.length) {
    memoryResults.innerHTML = "<p class='empty-state'>No semantic matches found.</p>";
    return;
  }

  data.matches.forEach((item) => {
    const card = document.createElement("article");
    card.className = "list-card";
    card.innerHTML = `
      <strong>${item.metadata?.title || "Untitled memory"}</strong>
      <p>${item.document}</p>
      <small>Score: ${Number(item.score || 0).toFixed(3)}</small>
      <small>Source: ${item.metadata?.source || "unknown"}</small>
    `;
    memoryResults.appendChild(card);
  });
}

async function handleTextSubmit() {
  const text = document.getElementById("textInput").value.trim();
  if (!text) {
    setOutput({ error: "Please paste text before submitting." });
    return;
  }

  setOutput({ status: "Processing text..." });
  const data = await postJson("/api/ingest/text", {
    text,
    model: selectedModel(),
    source: "ui-text-input",
  });
  state.archive = data.archive;
  setOutput(data);
  refreshTimeline();
}

async function handleUrlSubmit() {
  const url = document.getElementById("urlInput").value.trim();
  if (!url) {
    setOutput({ error: "Please enter a URL before submitting." });
    return;
  }

  setOutput({ status: "Fetching URL..." });
  const data = await postJson("/api/ingest/url", {
    url,
    model: selectedModel(),
  });
  state.archive = data.archive;
  setOutput(data);
  refreshTimeline();
}

async function exportArchive(format) {
  if (!state.archive) {
    setOutput({ error: "Generate an archive before exporting." });
    return;
  }

  const response = await fetch("/api/export", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ archive: state.archive, format }),
  });

  if (!response.ok) {
    const errorPayload = await response.json().catch(() => ({}));
    throw new Error(errorPayload.detail || "Export failed");
  }

  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `mind-archive.${format === "markdown" ? "md" : format}`;
  anchor.click();
  URL.revokeObjectURL(url);
}

document.getElementById("submitTextButton").addEventListener("click", () => {
  handleTextSubmit().catch((error) => setOutput({ error: error.message }));
});

document.getElementById("submitUrlButton").addEventListener("click", () => {
  handleUrlSubmit().catch((error) => setOutput({ error: error.message }));
});

document.getElementById("refreshTimelineButton").addEventListener("click", () => {
  refreshTimeline().catch((error) => setOutput({ error: error.message }));
});

document.getElementById("searchMemoryButton").addEventListener("click", () => {
  searchMemory().catch((error) => setOutput({ error: error.message }));
});

document.querySelectorAll("[data-export]").forEach((button) => {
  button.addEventListener("click", () => {
    exportArchive(button.dataset.export).catch((error) => setOutput({ error: error.message }));
  });
});

refreshTimeline().catch(() => {
  timelineDisplay.innerHTML = "<p class='empty-state'>Timeline could not be loaded yet.</p>";
});
