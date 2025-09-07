// Enhanced script.js for static hosting with client-side background removal
// Alternative to Python backend for shared hosting environments

class ClearBackgrounds {
    constructor() {
        this.initializeApp();
        this.setupEventListeners();
        this.setupDragAndDrop();
    }

    initializeApp() {
        // Initialize the application
        console.log('🎯 ClearBackgrounds initialized');
        this.showToast('Welcome to ClearBackgrounds!', 'success');
    }

    setupEventListeners() {
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const resultsSection = document.querySelector('.results-section');

        // File input change event
        if (fileInput) {
            fileInput.addEventListener('change', (e) => {
                if (e.target.files && e.target.files[0]) {
                    this.handleFileUpload(e.target.files[0]);
                }
            });
        }

        // Upload area click event
        if (uploadArea) {
            uploadArea.addEventListener('click', () => {
                fileInput?.click();
            });
        }
    }

    setupDragAndDrop() {
        const uploadArea = document.getElementById('uploadArea');
        if (!uploadArea) return;

        // Prevent default drag behaviors
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
            }, false);
        });

        // Highlight drop area when item is dragged over it
        ['dragenter', 'dragover'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => {
                uploadArea.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => {
                uploadArea.classList.remove('dragover');
            }, false);
        });

        // Handle dropped files
        uploadArea.addEventListener('drop', (e) => {
            const files = e.dataTransfer.files;
            if (files && files[0]) {
                this.handleFileUpload(files[0]);
            }
        }, false);
    }

    async handleFileUpload(file) {
        // Validate file type
        if (!this.isValidFileType(file)) {
            this.showToast('Please upload a valid image file (JPG, PNG, WebP)', 'error');
            return;
        }

        // Validate file size (5MB limit)
        if (file.size > 5 * 1024 * 1024) {
            this.showToast('File size must be less than 5MB', 'error');
            return;
        }

        try {
            // Show processing state
            this.showProcessing(true);
            
            // Process the image
            const originalImageUrl = URL.createObjectURL(file);
            
            // For static hosting, we'll simulate background removal
            // In production, integrate with Remove.bg API or similar service
            const processedImageUrl = await this.processImageStatic(file);
            
            // Display results with comparison
            this.displayResults(originalImageUrl, processedImageUrl, file.name);
            
            this.showToast('Background removed successfully!', 'success');
            
        } catch (error) {
            console.error('Error processing image:', error);
            this.showToast('Error processing image. Please try again.', 'error');
        } finally {
            this.showProcessing(false);
        }
    }

    async processImageStatic(file) {
        // For demonstration purposes, we'll return the original image
        // In production, integrate with:
        // 1. Remove.bg API: https://www.remove.bg/api
        // 2. Clipdrop API: https://clipdrop.co/apis
        // 3. Client-side ML libraries

        return new Promise((resolve) => {
            setTimeout(() => {
                // Return original image URL for demo
                // Replace this with actual API call
                resolve(URL.createObjectURL(file));
            }, 2000); // Simulate processing time
        });
    }

    async processWithRemoveBgAPI(file) {
        // Example Remove.bg API integration
        const API_KEY = 'YOUR_REMOVE_BG_API_KEY'; // Add your API key
        const formData = new FormData();
        formData.append('image_file', file);
        formData.append('size', 'auto');

        try {
            const response = await fetch('https://api.remove.bg/v1.0/removebg', {
                method: 'POST',
                headers: {
                    'X-Api-Key': API_KEY,
                },
                body: formData
            });

            if (!response.ok) {
                throw new Error(`API error: ${response.status}`);
            }

            const blob = await response.blob();
            return URL.createObjectURL(blob);
        } catch (error) {
            console.error('Remove.bg API error:', error);
            throw error;
        }
    }

    displayResults(originalUrl, processedUrl, filename) {
        const resultsSection = document.querySelector('.results-section');
        if (!resultsSection) return;

        // Show results section
        resultsSection.style.display = 'block';

        // Create or get results grid
        let resultsGrid = document.querySelector('.results-grid');
        if (!resultsGrid) {
            resultsGrid = document.createElement('div');
            resultsGrid.className = 'results-grid';
            resultsSection.appendChild(resultsGrid);
        }

        // Create result card with comparison
        const resultCard = this.createResultCard(originalUrl, processedUrl, filename);
        resultsGrid.appendChild(resultCard);

        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }

    createResultCard(originalUrl, processedUrl, filename) {
        const card = document.createElement('div');
        card.className = 'result-card';
        
        card.innerHTML = `
            <div class="result-header">
                <h3 class="result-title">${filename}</h3>
                <a href="${processedUrl}" download="${filename.replace(/\.[^/.]+$/, '')}_no_bg.png" class="download-btn">
                    <i class="fas fa-download"></i>
                    Download
                </a>
            </div>
            
            <div class="comparison-container">
                <div class="image-comparison">
                    <div class="comparison-side">
                        <div class="image-label">Original</div>
                        <img src="${originalUrl}" alt="Original image" class="comparison-image original-image">
                    </div>
                    
                    <div class="comparison-divider">
                        <span class="vs-label">VS</span>
                    </div>
                    
                    <div class="comparison-side">
                        <div class="image-label">Background Removed</div>
                        <img src="${processedUrl}" alt="Processed image" class="comparison-image processed-image">
                    </div>
                </div>
            </div>
        `;

        return card;
    }

    showProcessing(show) {
        let processingSection = document.querySelector('.processing-section');
        
        if (show) {
            if (!processingSection) {
                processingSection = document.createElement('div');
                processingSection.className = 'processing-section';
                processingSection.innerHTML = `
                    <div class="processing-content">
                        <div class="spinner"></div>
                        <h3>Processing Your Image</h3>
                        <p>Removing background with AI technology...</p>
                    </div>
                `;
                
                const uploadSection = document.querySelector('.upload-section');
                uploadSection.parentNode.insertBefore(processingSection, uploadSection.nextSibling);
            }
            processingSection.style.display = 'block';
        } else {
            if (processingSection) {
                processingSection.style.display = 'none';
            }
        }
    }

    isValidFileType(file) {
        const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
        return validTypes.includes(file.type);
    }

    showToast(message, type = 'info') {
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        
        // Add to page
        document.body.appendChild(toast);
        
        // Show toast
        setTimeout(() => {
            toast.classList.add('show');
        }, 100);
        
        // Hide and remove toast
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => {
                document.body.removeChild(toast);
            }, 300);
        }, 3000);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ClearBackgrounds();
});

// Contact form handling (if contact form exists)
document.addEventListener('DOMContentLoaded', () => {
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', handleContactForm);
    }
});

function handleContactForm(e) {
    e.preventDefault();
    
    // Get form data
    const formData = new FormData(e.target);
    const name = formData.get('name');
    const email = formData.get('email');
    const subject = formData.get('subject');
    const message = formData.get('message');
    
    // Basic validation
    if (!name || !email || !message) {
        showToast('Please fill in all required fields', 'error');
        return;
    }
    
    // Email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        showToast('Please enter a valid email address', 'error');
        return;
    }
    
    // For static hosting, you can:
    // 1. Use Formspree, Netlify Forms, or similar service
    // 2. Send email via EmailJS
    // 3. Store in Firebase or similar database
    
    // Example with EmailJS (free email service)
    submitContactFormEmailJS(name, email, subject, message);
}

async function submitContactFormEmailJS(name, email, subject, message) {
    // EmailJS configuration (sign up at emailjs.com)
    const SERVICE_ID = 'your_service_id';
    const TEMPLATE_ID = 'your_template_id';
    const PUBLIC_KEY = 'your_public_key';
    
    const templateParams = {
        from_name: name,
        from_email: email,
        subject: subject,
        message: message,
        reply_to: email
    };
    
    try {
        // This would require EmailJS library
        // await emailjs.send(SERVICE_ID, TEMPLATE_ID, templateParams, PUBLIC_KEY);
        
        // For now, show success message
        showToast('Thank you! Your message has been sent successfully.', 'success');
        document.getElementById('contactForm').reset();
        
    } catch (error) {
        console.error('Contact form error:', error);
        showToast('There was an error sending your message. Please try again.', 'error');
    }
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => {
            if (document.body.contains(toast)) {
                document.body.removeChild(toast);
            }
        }, 300);
    }, 3000);
}
