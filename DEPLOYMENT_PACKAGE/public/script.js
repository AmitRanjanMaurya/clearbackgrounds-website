// API Configuration - Auto-detect for production
const API_BASE_URL = window.location.origin;

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const processingSection = document.getElementById('processingSection');
const resultsSection = document.getElementById('resultsSection');
const resultsGrid = document.getElementById('resultsGrid');
const backgroundSection = document.getElementById('backgroundSection');
const toast = document.getElementById('toast');

// State
let isProcessing = false;
let originalProcessedImages = []; // Store original transparent images
let currentDisplayedImages = []; // Currently displayed images

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    initializeBackgroundControls();
    checkServerHealth();
});

// Event Listeners
function initializeEventListeners() {
    // Upload area click
    uploadArea.addEventListener('click', () => {
        if (!isProcessing) {
            fileInput.click();
        }
    });

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults);
        document.body.addEventListener(eventName, preventDefaults);
    });
}

// Prevent default behaviors
function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// Drag over handler
function handleDragOver(e) {
    uploadArea.classList.add('dragover');
}

// Drag leave handler
function handleDragLeave(e) {
    uploadArea.classList.remove('dragover');
}

// Drop handler
function handleDrop(e) {
    uploadArea.classList.remove('dragover');
    const files = e.dataTransfer.files;
    handleFiles(files);
}

// File select handler
function handleFileSelect(e) {
    const files = e.target.files;
    handleFiles(files);
}

// Handle multiple files
function handleFiles(files) {
    if (isProcessing) {
        showToast('Please wait for current processing to complete', 'warning');
        return;
    }

    const validFiles = Array.from(files).filter(file => {
        if (!file.type.startsWith('image/')) {
            showToast(`${file.name} is not a valid image file`, 'error');
            return false;
        }
        if (file.size > 10 * 1024 * 1024) { // 10MB limit
            showToast(`${file.name} is too large (max 10MB)`, 'error');
            return false;
        }
        return true;
    });

    if (validFiles.length === 0) {
        return;
    }

    processFiles(validFiles);
}

// Process files
async function processFiles(files) {
    setProcessingState(true);
    
    try {
        const results = [];
        
        for (const file of files) {
            showToast(`Processing ${file.name}...`, 'info');
            const result = await removeBackground(file);
            if (result) {
                results.push({
                    original: file,
                    processed: result
                });
            }
        }
        
        if (results.length > 0) {
            originalProcessedImages = results.map(r => ({...r, hasBackground: false})); // Store originals
            currentDisplayedImages = [...originalProcessedImages]; // Copy for display
            displayResults(currentDisplayedImages);
            showBackgroundSection(); // Show background addition options
            showToast(`Successfully processed ${results.length} image(s)`, 'success');
        } else {
            showToast('No images were processed successfully', 'error');
        }
        
    } catch (error) {
        console.error('Error processing files:', error);
        showToast('Error processing images. Please try again.', 'error');
    } finally {
        setProcessingState(false);
    }
}

// Remove background from single file
async function removeBackground(file) {
    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/remove-background`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to process image');
        }

        const blob = await response.blob();
        return blob;
        
    } catch (error) {
        console.error('Error removing background:', error);
        showToast(`Failed to process ${file.name}: ${error.message}`, 'error');
        return null;
    }
}

// Set processing state
function setProcessingState(processing) {
    isProcessing = processing;
    
    if (processing) {
        processingSection.style.display = 'block';
        uploadArea.style.opacity = '0.5';
        uploadArea.style.pointerEvents = 'none';
    } else {
        processingSection.style.display = 'none';
        uploadArea.style.opacity = '1';
        uploadArea.style.pointerEvents = 'auto';
    }
}

// Display results
function displayResults(results) {
    // Show results section
    resultsSection.style.display = 'block';
    
    // Clear previous results
    resultsGrid.innerHTML = '';
    
    results.forEach((result, index) => {
        const resultCard = createResultCard(result, index);
        resultsGrid.appendChild(resultCard);
    });
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Create result card
function createResultCard(result, index) {
    const card = document.createElement('div');
    card.className = 'result-card';
    
    const processedImageUrl = URL.createObjectURL(result.processed);
    const originalImageUrl = URL.createObjectURL(result.original);
    const fileExt = result.hasBackground ? 'jpg' : 'png';
    const fileName = result.original.name.replace(/\.[^/.]+$/, '') + 
                    (result.hasBackground ? '_with_bg.' + fileExt : '_no_bg.' + fileExt);
    
    card.innerHTML = `
        <div class="result-header">
            <div class="result-title">${fileName}</div>
            <a href="${processedImageUrl}" download="${fileName}" class="download-btn">
                <i class="fas fa-download"></i>
                Download
            </a>
        </div>
        <div class="comparison-container">
            <div class="image-comparison">
                <div class="comparison-side">
                    <div class="image-label">Original</div>
                    <img src="${originalImageUrl}" alt="Original image" class="comparison-image original-image">
                </div>
                <div class="comparison-divider">
                    <div class="vs-label">VS</div>
                </div>
                <div class="comparison-side">
                    <div class="image-label">Background Removed</div>
                    <img src="${processedImageUrl}" alt="Processed image" class="comparison-image processed-image">
                </div>
            </div>
        </div>
    `;
    
    // Clean up URLs when card is removed
    card.addEventListener('remove', () => {
        URL.revokeObjectURL(processedImageUrl);
        URL.revokeObjectURL(originalImageUrl);
    });
    
    return card;
}

// Show toast notification
function showToast(message, type = 'info') {
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.add('show');
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Check server health
async function checkServerHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            console.log('✅ Server is healthy');
        } else {
            throw new Error('Server health check failed');
        }
    } catch (error) {
        console.warn('⚠️ Server not available:', error.message);
        showToast('Server not available. Please start the backend server.', 'warning');
    }
}

// Utility function to format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Handle window resize
window.addEventListener('resize', () => {
    // Adjust layout if needed
});

// Handle page visibility change
document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') {
        // Check server health when page becomes visible
        checkServerHealth();
    }
});

// Background Addition Functionality
function initializeBackgroundControls() {
    // Tab switching
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');
    
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.dataset.tab;
            
            // Update active tab
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Update active panel
            tabPanels.forEach(panel => {
                panel.classList.remove('active');
                if (panel.id === `${targetTab}-panel`) {
                    panel.classList.add('active');
                }
            });
        });
    });
    
    // Color preset clicks
    const colorPresets = document.querySelectorAll('.color-preset');
    colorPresets.forEach(preset => {
        preset.addEventListener('click', () => {
            const color = preset.dataset.color;
            document.getElementById('solidColor').value = color;
        });
    });
    
    // Background image input
    const bgImageInput = document.getElementById('bgImageInput');
    bgImageInput.addEventListener('change', handleBackgroundImageSelect);
    
    // Apply background button
    const applyBtn = document.getElementById('applyBackgroundBtn');
    applyBtn.addEventListener('click', applyBackgroundToImages);
    
    // Reset background button
    const resetBtn = document.getElementById('resetBackgroundBtn');
    resetBtn.addEventListener('click', resetBackgrounds);
}

function showBackgroundSection() {
    backgroundSection.style.display = 'block';
    // Don't scroll since it's now part of the results section
}

function handleBackgroundImageSelect(e) {
    const file = e.target.files[0];
    if (file && file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const preview = document.getElementById('bgPreview');
            preview.innerHTML = `<img src="${e.target.result}" alt="Background preview">`;
        };
        reader.readAsDataURL(file);
    }
}

async function applyBackgroundToImages() {
    if (originalProcessedImages.length === 0) {
        showToast('No processed images available for background addition', 'warning');
        return;
    }
    
    setProcessingState(true);
    showToast('Adding backgrounds to images...', 'info');
    
    try {
        const activeTab = document.querySelector('.tab-btn.active').dataset.tab;
        const results = [];
        
        // Always use the original transparent images
        for (let i = 0; i < originalProcessedImages.length; i++) {
            const imageData = originalProcessedImages[i];
            const result = await addBackgroundToImage(imageData.processed, activeTab);
            
            if (result) {
                results.push({
                    original: imageData.original,
                    processed: result,
                    hasBackground: true
                });
            }
        }
        
        if (results.length > 0) {
            currentDisplayedImages = results; // Update currently displayed
            displayResults(currentDisplayedImages);
            showToast(`Successfully added backgrounds to ${results.length} image(s)`, 'success');
        } else {
            showToast('Failed to add backgrounds to images', 'error');
        }
        
    } catch (error) {
        console.error('Error adding backgrounds:', error);
        showToast('Error adding backgrounds. Please try again.', 'error');
    } finally {
        setProcessingState(false);
    }
}

async function addBackgroundToImage(imageBlob, backgroundType) {
    try {
        const formData = new FormData();
        formData.append('file', imageBlob);
        formData.append('background_type', backgroundType);
        
        if (backgroundType === 'solid') {
            const color = document.getElementById('solidColor').value;
            formData.append('background_color', color);
        } else if (backgroundType === 'gradient') {
            const color1 = document.getElementById('gradientColor1').value;
            const color2 = document.getElementById('gradientColor2').value;
            const direction = document.getElementById('gradientDirection').value;
            formData.append('gradient_color1', color1);
            formData.append('gradient_color2', color2);
            formData.append('gradient_direction', direction);
        } else if (backgroundType === 'image') {
            const bgImageInput = document.getElementById('bgImageInput');
            if (bgImageInput.files[0]) {
                formData.append('background_image', bgImageInput.files[0]);
            } else {
                throw new Error('Please select a background image');
            }
        }
        
        const response = await fetch(`${API_BASE_URL}/add-background`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to add background');
        }
        
        const blob = await response.blob();
        return blob;
        
    } catch (error) {
        console.error('Error adding background:', error);
        showToast(`Failed to add background: ${error.message}`, 'error');
        return null;
    }
}

function resetBackgrounds() {
    if (originalProcessedImages.length === 0) {
        showToast('No images to reset', 'warning');
        return;
    }
    
    // Reset to original transparent images
    currentDisplayedImages = originalProcessedImages.map(img => ({
        original: img.original,
        processed: img.processed,
        hasBackground: false
    }));
    
    displayResults(currentDisplayedImages);
    showToast('Backgrounds reset to transparent', 'success');
}
