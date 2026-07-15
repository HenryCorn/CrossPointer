"use strict";

const screens = {
  upload: document.getElementById("screen-upload"),
  options: document.getElementById("screen-options"),
  loading: document.getElementById("screen-loading"),
  result: document.getElementById("screen-result"),
  error: document.getElementById("screen-error"),
};

let photoBlob = null;
let pdfBytes = null;
let pngBytes = null;

function show(name) {
  for (const [key, el] of Object.entries(screens)) el.hidden = key !== name;
  window.scrollTo(0, 0);
}

function fail(message) {
  document.getElementById("error-message").textContent =
    message || "Please try again. If it keeps happening, try a different photo.";
  show("error");
}

// ---- photo selection -------------------------------------------------------

const fileInput = document.getElementById("file-input");
const dropzone = document.getElementById("dropzone");

fileInput.addEventListener("change", () => {
  if (fileInput.files[0]) acceptPhoto(fileInput.files[0]);
});

dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropzone.classList.add("dragover");
});
dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  if (e.dataTransfer.files[0]) acceptPhoto(e.dataTransfer.files[0]);
});

async function acceptPhoto(file) {
  if (!file.type.startsWith("image/")) {
    fail("That file is not a photo. Please choose a JPG or PNG picture.");
    return;
  }
  try {
    photoBlob = await shrinkImage(file, 1500);
  } catch {
    fail("We could not read that photo. Please try a different one.");
    return;
  }
  document.getElementById("thumbnail").src = URL.createObjectURL(photoBlob);
  show("options");
}

// Downscale in the browser so uploads stay small (phone photos can be 10 MB+
// and the server accepts at most ~4.5 MB).
function shrinkImage(file, maxSide) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      const scale = Math.min(1, maxSide / Math.max(img.width, img.height));
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(img.width * scale);
      canvas.height = Math.round(img.height * scale);
      canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
      canvas.toBlob(
        (blob) => (blob ? resolve(blob) : reject(new Error("encode failed"))),
        "image/jpeg",
        0.92
      );
    };
    img.onerror = () => reject(new Error("decode failed"));
    img.src = URL.createObjectURL(file);
  });
}

document.getElementById("change-photo").addEventListener("click", () => {
  fileInput.value = "";
  show("upload");
});

// ---- option pickers --------------------------------------------------------

function setupChoices(containerId) {
  const container = document.getElementById(containerId);
  container.addEventListener("click", (e) => {
    const button = e.target.closest("button");
    if (!button) return;
    container.querySelectorAll("button").forEach((b) => b.classList.remove("selected"));
    button.classList.add("selected");
  });
}
setupChoices("size-choices");
setupChoices("color-choices");

function selectedValue(containerId) {
  return document.querySelector(`#${containerId} button.selected`).dataset.value;
}

// ---- generate --------------------------------------------------------------

document.getElementById("generate-button").addEventListener("click", async () => {
  show("loading");
  const form = new FormData();
  form.append("image", photoBlob, "photo.jpg");
  form.append("size", selectedValue("size-choices"));
  form.append("colors", selectedValue("color-choices"));

  let resp;
  try {
    resp = await fetch("/api/generate", { method: "POST", body: form });
  } catch {
    fail("We could not reach the server. Please check your internet connection and try again.");
    return;
  }
  if (!resp.ok) {
    let message = "";
    try {
      message = (await resp.json()).detail;
    } catch { /* keep default */ }
    fail(message);
    return;
  }

  const body = await resp.json();
  pdfBytes = base64ToBytes(body.pdf_base64);
  pngBytes = base64ToBytes(body.png_base64);

  const s = body.stats;
  document.getElementById("result-stats").textContent =
    `${s.width} × ${s.height} stitches  ·  ${s.colors} thread colors  ·  ` +
    `about ${s.width_cm} × ${s.height_cm} cm on standard (14-count) fabric`;
  document.getElementById("result-preview").src =
    `data:image/png;base64,${body.preview_base64}`;
  show("result");
});

function base64ToBytes(b64) {
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes;
}

function download(bytes, mime, filename) {
  const url = URL.createObjectURL(new Blob([bytes], { type: mime }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}

document.getElementById("download-pdf").addEventListener("click", () =>
  download(pdfBytes, "application/pdf", "cross-stitch-pattern.pdf")
);
document.getElementById("download-png").addEventListener("click", () =>
  download(pngBytes, "image/png", "cross-stitch-chart.png")
);

// ---- reset -----------------------------------------------------------------

for (const id of ["start-over", "try-again"]) {
  document.getElementById(id).addEventListener("click", () => {
    fileInput.value = "";
    photoBlob = pdfBytes = pngBytes = null;
    show("upload");
  });
}
