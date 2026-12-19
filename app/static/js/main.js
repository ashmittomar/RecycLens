
const imageInput = document.getElementById("imageInput");
const dropZone = document.getElementById("dropZone");
const previewContainer = document.getElementById("previewContainer");
const imagePreview = document.getElementById("imagePreview");
const fileName = document.getElementById("fileName");
const fileSize = document.getElementById("fileSize");
const removeImage = document.getElementById("removeImage");
const uploadForm = document.getElementById("uploadForm");
const analyseButton = document.getElementById("analyseButton");

const MAX_FILE_SIZE = 8 * 1024 * 1024;
const ALLOWED_TYPES = ["image/jpeg", "image/png"];

let currentImageURL = null;

// Clean up the previous image preview
function clearPreview() {
    if (currentImageURL) {
        URL.revokeObjectURL(currentImageURL);
        currentImageURL = null;
    }

    imagePreview.src = "";
    fileName.textContent = "";
    fileSize.textContent = "";

    previewContainer.classList.add("hidden");
    dropZone.classList.remove("hidden");
}

// Display selected image
function displaySelectedFile(file) {
    if (!file) return;

    // Validate file type
    if (!ALLOWED_TYPES.includes(file.type)) {
        alert("Please upload a JPG, JPEG or PNG image.");
        imageInput.value = "";
        clearPreview();
        return;
    }

    // Validate file size
    if (file.size > MAX_FILE_SIZE) {
        alert("Image size must not exceed 8 MB.");
        imageInput.value = "";
        clearPreview();
        return;
    }

    // Remove previous preview URL
    if (currentImageURL) {
        URL.revokeObjectURL(currentImageURL);
    }

    // Generate new preview
    currentImageURL = URL.createObjectURL(file);

    imagePreview.src = currentImageURL;
    fileName.textContent = file.name;
    fileSize.textContent =
        (file.size / (1024 * 1024)).toFixed(2) + " MB";

    previewContainer.classList.remove("hidden");
    dropZone.classList.add("hidden");
}

// Browse image
if (imageInput) {
    imageInput.addEventListener("change", function () {
        displaySelectedFile(this.files[0]);
    });
}

// Remove selected image
if (removeImage) {
    removeImage.addEventListener("click", function () {
        imageInput.value = "";
        clearPreview();
    });
}

// Drag and drop functionality
if (dropZone && imageInput) {

    ["dragenter", "dragover"].forEach(eventName => {
        dropZone.addEventListener(eventName, function (event) {
            event.preventDefault();
            dropZone.classList.add("drag-over");
        });
    });

    ["dragleave", "drop"].forEach(eventName => {
        dropZone.addEventListener(eventName, function (event) {
            event.preventDefault();
            dropZone.classList.remove("drag-over");
        });
    });

    dropZone.addEventListener("drop", function (event) {
        const files = event.dataTransfer.files;

        if (files.length > 0) {
            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(files[0]);

            imageInput.files = dataTransfer.files;
            displaySelectedFile(files[0]);
        }
    });
}

// Form submission
if (uploadForm) {
    uploadForm.addEventListener("submit", function (event) {

        if (!imageInput.files || imageInput.files.length === 0) {
            event.preventDefault();
            alert("Please select an image first.");
            return;
        }

        analyseButton.disabled = true;
        analyseButton.innerHTML = "ANALYSING YOUR IMAGE...";
    });
}
