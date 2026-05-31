const form = document.querySelector("#convert-form");
const fileInput = document.querySelector("#file-input");
const statusText = document.querySelector("#status-text");
const output = document.querySelector("#output");
const copyButton = document.querySelector("#copy-button");
const downloadButton = document.querySelector("#download-button");

let latestFilename = "converted.md";

const setStatus = (message) => {
  statusText.textContent = message;
};

const setActionsEnabled = (enabled) => {
  copyButton.disabled = !enabled;
  downloadButton.disabled = !enabled;
};

const convertFile = async (file) => {
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  output.value = "";
  setActionsEnabled(false);
  setStatus(`Converting ${file.name}...`);

  try {
    const response = await fetch("/api/convert", {
      method: "POST",
      body: formData,
    });

    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.detail || "Conversion failed.");
    }

    output.value = payload.markdown || "";
    latestFilename = `${file.name.replace(/\.[^.]+$/, "") || "converted"}.md`;
    setActionsEnabled(Boolean(output.value));
    setStatus(`Converted ${payload.filename} in ${payload.elapsedMs} ms.`);
  } catch (error) {
    output.value = "";
    setActionsEnabled(false);
    setStatus(error.message);
  }
};

fileInput.addEventListener("change", () => {
  convertFile(fileInput.files[0]);
});

["dragenter", "dragover"].forEach((eventName) => {
  form.addEventListener(eventName, (event) => {
    event.preventDefault();
    form.classList.add("is-dragging");
  });
});

["dragleave", "drop"].forEach((eventName) => {
  form.addEventListener(eventName, (event) => {
    event.preventDefault();
    form.classList.remove("is-dragging");
  });
});

form.addEventListener("drop", (event) => {
  const file = event.dataTransfer.files[0];
  fileInput.files = event.dataTransfer.files;
  convertFile(file);
});

copyButton.addEventListener("click", async () => {
  if (!output.value) return;

  await navigator.clipboard.writeText(output.value);
  setStatus("Markdown copied to clipboard.");
});

downloadButton.addEventListener("click", () => {
  if (!output.value) return;

  const blob = new Blob([output.value], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = latestFilename;
  anchor.click();
  URL.revokeObjectURL(url);
});

