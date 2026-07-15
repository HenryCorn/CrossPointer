"use strict";

const I18N = {
  en: {
    page_title: "CrossPointer — Turn your photo into a cross-stitch pattern",
    subtitle: "Turn any photo into a cross-stitch pattern you can print and stitch.",
    step1_label: "Step 1 of 2",
    choose_button: "📷 Choose your photo",
    drag_hint: "or drag a photo here",
    privacy: "Your photo is only used to make the pattern.<br>It is never saved or shared.",
    step2_label: "Step 2 of 2",
    thumbnail_alt: "Your chosen photo",
    change_photo: "Choose a different photo",
    size_legend: "How big should the pattern be?",
    size_small_label: "Small",
    size_small_hint: "about 11 cm — quick to stitch",
    size_medium_label: "Medium",
    size_medium_hint: "about 18 cm — most popular",
    size_large_label: "Large",
    size_large_hint: "about 27 cm — lots of detail",
    colors_legend: "How many thread colors?",
    colors_few_label: "Few",
    colors_few_hint: "15 colors — simpler to stitch",
    colors_normal_label: "Normal",
    colors_normal_hint: "30 colors — most popular",
    colors_many_label: "Many",
    colors_many_hint: "50 colors — prettiest result",
    generate_button: "✨ Make my pattern",
    loading_text: "Making your pattern…",
    loading_hint: "This usually takes less than a minute. Please keep this page open.",
    result_heading: "🎉 Your pattern is ready!",
    preview_alt: "Preview of your cross-stitch pattern",
    download_pdf: "⬇️ Download pattern (PDF)",
    download_png: "⬇️ Download chart picture",
    result_hint: "The PDF has everything you need: the chart, the list of DMC threads to buy, and the finished size.",
    start_over: "Start over with a new photo",
    error_heading: "😟 Something went wrong",
    try_again: "Try again",
    result_stats: (s) =>
      `${s.width} × ${s.height} stitches  ·  ${s.colors} thread colors  ·  ` +
      `about ${s.width_cm} × ${s.height_cm} cm on standard (14-count) fabric`,
    err_default: "Please try again. If it keeps happening, try a different photo.",
    err_not_a_photo: "That file is not a photo. Please choose a JPG or PNG picture.",
    err_read_failed: "We could not read that photo. Please try a different one.",
    err_network: "We could not reach the server. Please check your internet connection and try again.",
    err_file_too_large: "That photo is too large. Please use a smaller photo.",
    err_not_an_image: "That file does not look like a photo. Please upload a JPG or PNG image.",
    pdf_filename: "cross-stitch-pattern.pdf",
    png_filename: "cross-stitch-chart.png",
  },
  es: {
    page_title: "CrossPointer — Convierte tu foto en un patrón de punto de cruz",
    subtitle: "Convierte cualquier foto en un patrón de punto de cruz que puedes imprimir y coser.",
    step1_label: "Paso 1 de 2",
    choose_button: "📷 Elige tu foto",
    drag_hint: "o arrastra una foto aquí",
    privacy: "Tu foto solo se usa para crear el patrón.<br>Nunca se guarda ni se comparte.",
    step2_label: "Paso 2 de 2",
    thumbnail_alt: "Tu foto elegida",
    change_photo: "Elegir otra foto",
    size_legend: "¿Qué tamaño debe tener el patrón?",
    size_small_label: "Pequeño",
    size_small_hint: "unos 11 cm — rápido de coser",
    size_medium_label: "Mediano",
    size_medium_hint: "unos 18 cm — el más popular",
    size_large_label: "Grande",
    size_large_hint: "unos 27 cm — mucho detalle",
    colors_legend: "¿Cuántos colores de hilo?",
    colors_few_label: "Pocos",
    colors_few_hint: "15 colores — más fácil de coser",
    colors_normal_label: "Normal",
    colors_normal_hint: "30 colores — el más popular",
    colors_many_label: "Muchos",
    colors_many_hint: "50 colores — resultado más bonito",
    generate_button: "✨ Crear mi patrón",
    loading_text: "Creando tu patrón…",
    loading_hint: "Esto suele tardar menos de un minuto. Por favor, no cierres esta página.",
    result_heading: "🎉 ¡Tu patrón está listo!",
    preview_alt: "Vista previa de tu patrón de punto de cruz",
    download_pdf: "⬇️ Descargar patrón (PDF)",
    download_png: "⬇️ Descargar imagen del gráfico",
    result_hint: "El PDF tiene todo lo que necesitas: el gráfico, la lista de hilos DMC para comprar y el tamaño final.",
    start_over: "Empezar de nuevo con otra foto",
    error_heading: "😟 Algo salió mal",
    try_again: "Intentar de nuevo",
    result_stats: (s) =>
      `${s.width} × ${s.height} puntos  ·  ${s.colors} colores de hilo  ·  ` +
      `unos ${s.width_cm} × ${s.height_cm} cm en tela estándar (14 puntos)`,
    err_default: "Por favor, inténtalo de nuevo. Si sigue ocurriendo, prueba con otra foto.",
    err_not_a_photo: "Ese archivo no es una foto. Por favor, elige una imagen JPG o PNG.",
    err_read_failed: "No pudimos leer esa foto. Por favor, prueba con otra.",
    err_network: "No pudimos conectar con el servidor. Comprueba tu conexión a internet e inténtalo de nuevo.",
    err_file_too_large: "Esa foto es demasiado grande. Por favor, usa una foto más pequeña.",
    err_not_an_image: "Ese archivo no parece una foto. Por favor, sube una imagen JPG o PNG.",
    pdf_filename: "patron-punto-de-cruz.pdf",
    png_filename: "grafico-punto-de-cruz.png",
  },
};

let lang = localStorage.getItem("cp_lang");
if (!lang) {
  lang = (navigator.language || "").toLowerCase().startsWith("es") ? "es" : "en";
}
if (!I18N[lang]) lang = "en";

function t(key) {
  return I18N[lang][key] ?? I18N.en[key] ?? key;
}

function applyTranslations() {
  document.documentElement.lang = lang;
  document.title = t("page_title");
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-html]").forEach((el) => {
    el.innerHTML = t(el.dataset.i18nHtml);
  });
  document.querySelectorAll("[data-i18n-alt]").forEach((el) => {
    el.alt = t(el.dataset.i18nAlt);
  });
  document.querySelectorAll("#lang-toggle button").forEach((b) => {
    b.classList.toggle("selected", b.dataset.lang === lang);
  });
}

document.getElementById("lang-toggle").addEventListener("click", (e) => {
  const button = e.target.closest("button[data-lang]");
  if (!button || button.dataset.lang === lang) return;
  lang = button.dataset.lang;
  localStorage.setItem("cp_lang", lang);
  applyTranslations();
});

applyTranslations();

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

function fail(errorKey) {
  document.getElementById("error-message").textContent = t(errorKey || "err_default");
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
    fail("err_not_a_photo");
    return;
  }
  try {
    photoBlob = await shrinkImage(file, 1500);
  } catch {
    fail("err_read_failed");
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

// Maps the API's machine-readable error codes to translation keys.
const API_ERROR_KEYS = {
  file_too_large: "err_file_too_large",
  not_an_image: "err_not_an_image",
  invalid_size: "err_default",
  invalid_colors: "err_default",
};

document.getElementById("generate-button").addEventListener("click", async () => {
  show("loading");
  const form = new FormData();
  form.append("image", photoBlob, "photo.jpg");
  form.append("size", selectedValue("size-choices"));
  form.append("colors", selectedValue("color-choices"));
  form.append("lang", lang);

  let resp;
  try {
    resp = await fetch("/api/generate", { method: "POST", body: form });
  } catch {
    fail("err_network");
    return;
  }
  if (!resp.ok) {
    let errorKey = "err_default";
    try {
      const code = (await resp.json()).detail?.error;
      if (code && API_ERROR_KEYS[code]) errorKey = API_ERROR_KEYS[code];
    } catch { /* keep default */ }
    fail(errorKey);
    return;
  }

  const body = await resp.json();
  pdfBytes = base64ToBytes(body.pdf_base64);
  pngBytes = base64ToBytes(body.png_base64);

  document.getElementById("result-stats").textContent = t("result_stats")(body.stats);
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
  download(pdfBytes, "application/pdf", t("pdf_filename"))
);
document.getElementById("download-png").addEventListener("click", () =>
  download(pngBytes, "image/png", t("png_filename"))
);

// ---- reset -----------------------------------------------------------------

for (const id of ["start-over", "try-again"]) {
  document.getElementById(id).addEventListener("click", () => {
    fileInput.value = "";
    photoBlob = pdfBytes = pngBytes = null;
    show("upload");
  });
}
