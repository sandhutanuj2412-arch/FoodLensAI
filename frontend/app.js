/**
 * FoodLens AI — Frontend Application Logic
 * Integrates image upload, validation, preview, and FastAPI backend classification.
 */

// 1. Configurable API Base URL
const DEFAULT_API_BASE =
  window.location.port === "8000"
    ? window.location.origin
    : "http://127.0.0.1:8000";

function getApiBaseUrl() {
  return (
    localStorage.getItem("foodlens_api_url") ||
    window.FOODLENS_API_URL ||
    DEFAULT_API_BASE
  );
}

function setApiBaseUrl(url) {
  const sanitized = url.trim().replace(/\/+$/, "");
  localStorage.setItem("foodlens_api_url", sanitized);
  return sanitized;
}

// 2. State
let currentFile = null;
let currentObjectUrl = null;
let isClassifying = false;

// 3. Supported Food Classes (30 Indian Dishes)
const ALL_CLASSES = [
  "aloo_gobi", "aloo_masala", "bhindi_masala", "biryani", "burger",
  "butter_naan", "chai", "chapati", "chicken_curry", "chole",
  "chole_bhature", "coconut_chutney", "dal_makhani", "dhokla", "dum_aloo",
  "fish_curry", "fried_rice", "ghevar", "green_chutney", "gulab_jamun",
  "idli", "jalebi", "kaathi_rolls", "kadai_paneer", "kebab",
  "kheer", "kulfi", "lassi", "masala_dosa", "modak"
];

const MAX_FILE_SIZE = 15 * 1024 * 1024; // 15 MB
const ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp", ".bmp"];

// 4. DOM Elements
const dropZone = document.getElementById("drop-zone");
const fileInput = document.getElementById("file-input");
const browseBtn = document.getElementById("browse-btn");
const previewSection = document.getElementById("preview-section");
const imagePreview = document.getElementById("image-preview");
const previewFilename = document.getElementById("preview-filename");
const previewFilesize = document.getElementById("preview-filesize");
const classifyBtn = document.getElementById("classify-btn");
const removeBtn = document.getElementById("remove-btn");
const scannerLine = document.getElementById("scanner-line");
const loadingState = document.getElementById("loading-state");
const errorBanner = document.getElementById("error-banner");
const errorTitle = document.getElementById("error-title");
const errorMessage = document.getElementById("error-message");
const retryBtn = document.getElementById("retry-btn");
const dismissErrorBtn = document.getElementById("dismiss-error-btn");
const resultsSection = document.getElementById("results-section");
const topFoodName = document.getElementById("top-food-name");
const topConfidenceValue = document.getElementById("top-confidence-value");
const topProgressFill = document.getElementById("top-progress-fill");
const candidatesList = document.getElementById("candidates-list");
const resetBtn = document.getElementById("reset-btn");
const healthBadge = document.getElementById("health-badge");
const healthText = document.getElementById("health-text");
const settingsToggleBtn = document.getElementById("settings-toggle-btn");
const settingsPanel = document.getElementById("settings-panel");
const apiUrlInput = document.getElementById("api-url-input");
const saveApiUrlBtn = document.getElementById("save-api-url-btn");
const classesChips = document.getElementById("classes-chips");

// Helper: Format class name for display (e.g. 'chole_bhature' -> 'Chole Bhature')
function formatClassName(name) {
  if (!name) return "";
  return name
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}

// Helper: Format file size (bytes to KB/MB)
function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

// Populate classes chips accordion
function renderClassesChips() {
  classesChips.innerHTML = ALL_CLASSES.map(
    (cls) => `<span class="class-chip">${formatClassName(cls)}</span>`
  ).join("");
}

// 5. Backend Health Check
async function checkBackendHealth() {
  const baseUrl = getApiBaseUrl();
  healthBadge.className = "status-pill status-checking";
  healthText.textContent = "Checking API...";

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 4000);

    const resp = await fetch(`${baseUrl}/health`, {
      method: "GET",
      signal: controller.signal,
    });
    clearTimeout(timeoutId);

    if (resp.ok) {
      const data = await resp.json();
      if (data.model_loaded) {
        healthBadge.className = "status-pill status-online";
        healthText.textContent = `Online • ${data.num_classes || 30} Classes`;
        return true;
      }
    }
    throw new Error("Model not ready");
  } catch (err) {
    healthBadge.className = "status-pill status-offline";
    healthText.textContent = "Backend Offline";
    console.warn("Backend health check failed:", err.message);
    return false;
  }
}

// 6. Validation
function validateFile(file) {
  if (!file) {
    return { valid: false, error: "No file selected." };
  }

  // Size validation
  if (file.size === 0) {
    return {
      valid: false,
      error: "The selected file is empty (0 bytes). Please select a valid photo.",
    };
  }

  if (file.size > MAX_FILE_SIZE) {
    return {
      valid: false,
      error: `File size exceeds the 15 MB limit (${formatBytes(file.size)}). Please choose a smaller image.`,
    };
  }

  // Type / extension validation
  const lowerName = file.name.toLowerCase();
  const hasValidExt = ALLOWED_EXTENSIONS.some((ext) => lowerName.endsWith(ext));
  const isImageMime = file.type.startsWith("image/");

  if (!hasValidExt && !isImageMime) {
    return {
      valid: false,
      error: "Unsupported file type. Please upload a JPEG, PNG, WEBP, or BMP image.",
    };
  }

  return { valid: true };
}

// 7. File Selection & Preview Handling
function handleFileSelected(file) {
  hideError();
  resultsSection.classList.add("hidden");

  const validation = validateFile(file);
  if (!validation.valid) {
    showError("File Validation Error", validation.error);
    return;
  }

  currentFile = file;

  // Revoke previous URL if any
  if (currentObjectUrl) {
    URL.revokeObjectURL(currentObjectUrl);
  }

  currentObjectUrl = URL.createObjectURL(file);
  imagePreview.src = currentObjectUrl;
  previewFilename.textContent = file.name;
  previewFilesize.textContent = formatBytes(file.size);

  dropZone.classList.add("hidden");
  previewSection.classList.remove("hidden");
}

function removeCurrentFile() {
  currentFile = null;
  if (currentObjectUrl) {
    URL.revokeObjectURL(currentObjectUrl);
    currentObjectUrl = null;
  }
  fileInput.value = "";
  imagePreview.src = "";
  previewSection.classList.add("hidden");
  dropZone.classList.remove("hidden");
  resultsSection.classList.add("hidden");
  hideError();
}

// 8. Error Presentation
function showError(title, message) {
  errorTitle.textContent = title;
  errorMessage.textContent = message;
  errorBanner.classList.remove("hidden");
  // Show retry button only if we have a current file
  if (currentFile) {
    retryBtn.classList.remove("hidden");
  } else {
    retryBtn.classList.add("hidden");
  }
}

function hideError() {
  errorBanner.classList.add("hidden");
}

// 9. Classification Inference
async function classifyCurrentFood() {
  if (!currentFile || isClassifying) return;

  hideError();
  isClassifying = true;

  // Update UI to loading state
  classifyBtn.disabled = true;
  classifyBtn.querySelector(".btn-text").textContent = "Analyzing...";
  classifyBtn.querySelector(".btn-spinner").classList.remove("hidden");
  scannerLine.classList.remove("hidden");
  loadingState.classList.remove("hidden");
  resultsSection.classList.add("hidden");

  const formData = new FormData();
  // Field name MUST strictly be 'file' to match FastAPI parameter `file: UploadFile = File(...)`
  formData.append("file", currentFile, currentFile.name);

  const baseUrl = getApiBaseUrl();

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 20000); // 20s timeout for cold start / CPU inference

    const response = await fetch(`${baseUrl}/predict`, {
      method: "POST",
      body: formData,
      signal: controller.signal,
    });
    clearTimeout(timeoutId);

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      let message = `Server responded with status ${response.status}.`;
      if (data && data.detail) {
        message = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
      }
      throw new Error(message);
    }

    if (!data || !data.top_predictions) {
      throw new Error("Invalid response format received from prediction API.");
    }

    displayResults(data);
  } catch (err) {
    console.error("Classification error:", err);
    let title = "Classification Failed";
    let message = err.message;

    if (err.name === "AbortError") {
      message = "Request timed out after 20 seconds. Please verify the FastAPI backend is running.";
    } else if (err.message.includes("Failed to fetch") || err.message.includes("NetworkError")) {
      title = "Cannot Connect to Backend";
      message = `Unable to reach API at ${baseUrl}. Ensure FastAPI is running (.venv/bin/uvicorn backend.main:app) and CORS allows this origin.`;
      checkBackendHealth();
    }

    showError(title, message);
  } finally {
    isClassifying = false;
    classifyBtn.disabled = false;
    classifyBtn.querySelector(".btn-text").textContent = "Classify Dish";
    classifyBtn.querySelector(".btn-spinner").classList.add("hidden");
    scannerLine.classList.add("hidden");
    loadingState.classList.add("hidden");
  }
}

// 10. Display Results
function displayResults(data) {
  const topResult = data.top_predictions[0];
  topFoodName.textContent = formatClassName(topResult.class_name);
  topConfidenceValue.textContent = `${topResult.confidence_percentage.toFixed(1)}%`;

  // Animate top progress bar
  setTimeout(() => {
    topProgressFill.style.width = `${Math.min(100, Math.max(2, topResult.confidence_percentage))}%`;
  }, 100);

  // Render top 3 candidates list
  candidatesList.innerHTML = data.top_predictions
    .map((cand) => {
      const pct = cand.confidence_percentage.toFixed(1);
      return `
        <div class="candidate-row">
          <span class="candidate-rank">#${cand.rank}</span>
          <div class="candidate-info">
            <span class="candidate-name">${formatClassName(cand.class_name)}</span>
            <div class="candidate-bar-bg">
              <div class="candidate-bar-fill" style="width: ${Math.min(100, Math.max(1, cand.confidence_percentage))}%"></div>
            </div>
          </div>
          <span class="candidate-percent">${pct}%</span>
        </div>
      `;
    })
    .join("");

  resultsSection.classList.remove("hidden");
  resultsSection.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

// 11. Event Listeners Setup
function setupEventListeners() {
  // Drag & drop on dropZone
  ["dragenter", "dragover"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.add("drag-active");
    });
  });

  ["dragleave", "drop"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropZone.classList.remove("drag-active");
    });
  });

  dropZone.addEventListener("drop", (e) => {
    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      handleFileSelected(files[0]);
    }
  });

  // Clicking drop zone triggers hidden file input
  dropZone.addEventListener("click", () => fileInput.click());
  browseBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    fileInput.click();
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFileSelected(e.target.files[0]);
    }
  });

  // Action buttons
  removeBtn.addEventListener("click", removeCurrentFile);
  classifyBtn.addEventListener("click", classifyCurrentFood);
  retryBtn.addEventListener("click", classifyCurrentFood);
  dismissErrorBtn.addEventListener("click", hideError);

  resetBtn.addEventListener("click", () => {
    removeCurrentFile();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  // Settings Drawer Toggle
  settingsToggleBtn.addEventListener("click", () => {
    settingsPanel.classList.toggle("hidden");
    if (!settingsPanel.classList.contains("hidden")) {
      apiUrlInput.value = getApiBaseUrl();
      apiUrlInput.focus();
    }
  });

  saveApiUrlBtn.addEventListener("click", () => {
    const newUrl = apiUrlInput.value.trim();
    if (newUrl) {
      setApiBaseUrl(newUrl);
      settingsPanel.classList.add("hidden");
      checkBackendHealth();
    }
  });
}

// 12. Initialization
function init() {
  apiUrlInput.value = getApiBaseUrl();
  renderClassesChips();
  setupEventListeners();
  checkBackendHealth();
}

// Start application
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}
 