# 🐍 ClearBackgrounds - Python Deployment Guide for Hostliger cPanel

## 🎯 **Perfect! Your Hostliger Supports Python Apps!**

Based on your cPanel screenshot, I can see you have "Setup Python App" available. This means you can deploy the **full AI-powered backend** with real background removal functionality!

## 🚀 **Python Deployment Steps for Hostliger**

### **Step 1: Setup Python Application in cPanel**

1. **Access cPanel** → Click on "Setup Python App"
2. **Create New Application**:
   ```
   Application startup file: app.py
   Application Entry point: app
   Python version: 3.8+ (latest available)
   Application Root: /home/yourusername/clearbackgrounds
   Application URL: / (or subdomain if preferred)
   ```

### **Step 2: Prepare Backend Files**

Create a deployment-ready structure:

```
/home/yourusername/clearbackgrounds/
├── app.py                 # Main FastAPI application
├── requirements.txt       # Python dependencies
├── public/               # Frontend files
│   ├── index.html
│   ├── about.html
│   ├── contact.html
│   ├── privacy.html
│   ├── terms.html
│   ├── style.css
│   ├── script.js
│   ├── robots.txt
│   ├── sitemap.xml
│   └── .htaccess
└── uploads/              # Image processing directory
```

### **Step 3: Create Production-Ready app.py**

Let me create an optimized app.py for Hostliger hosting:

```python
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
import io
from PIL import Image
from rembg import remove
import uuid
from pathlib import Path

# Create FastAPI app
app = FastAPI(
    title="ClearBackgrounds.com API",
    description="AI-powered background removal service",
    version="1.0.0"
)

# Configure CORS for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for your domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories
UPLOAD_DIR = Path("uploads")
PUBLIC_DIR = Path("public")
UPLOAD_DIR.mkdir(exist_ok=True)

# Mount static files (frontend)
app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="public")

@app.post("/api/remove-background")
async def remove_background(file: UploadFile = File(...)):
    """Remove background from uploaded image"""
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read and process image
        contents = await file.read()
        input_image = Image.open(io.BytesIO(contents))
        
        # Remove background using AI
        output_image = remove(input_image)
        
        # Save processed image
        filename = f"{uuid.uuid4()}.png"
        output_path = UPLOAD_DIR / filename
        
        output_image.save(output_path, "PNG")
        
        # Return processed image
        return FileResponse(
            output_path,
            media_type="image/png",
            filename=f"removed_bg_{filename}",
            headers={"Cache-Control": "no-cache"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "ClearBackgrounds API"}

# For production deployment
if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000)),
        reload=False
    )
```

### **Step 4: Create requirements.txt**

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
pillow==10.1.0
rembg==2.0.50
numpy==1.24.3
onnxruntime==1.16.3
```

### **Step 5: Upload Files to Hostliger**

1. **Backend Files** → Upload to application root:
   ```
   /home/yourusername/clearbackgrounds/
   ├── app.py
   ├── requirements.txt
   └── uploads/ (create folder)
   ```

2. **Frontend Files** → Upload to `/public/` folder:
   ```
   /home/yourusername/clearbackgrounds/public/
   ├── index.html
   ├── about.html
   ├── contact.html
   ├── privacy.html
   ├── terms.html
   ├── style.css
   ├── script.js
   ├── robots.txt
   ├── sitemap.xml
   └── .htaccess
   ```

### **Step 6: Install Dependencies**

In your Python app configuration:
1. Click "Setup Python App"
2. Open your application
3. Go to "Terminal" or use pip install:
   ```bash
   pip install -r requirements.txt
   ```

### **Step 7: Update Frontend JavaScript**

Update the API endpoint in `script.js`:

```javascript
// Update the API base URL
const API_BASE_URL = ''; // Empty for same domain
const REMOVE_BG_ENDPOINT = '/api/remove-background';

// Update the fetch call in handleFileUpload function
async function processImage(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(REMOVE_BG_ENDPOINT, {
        method: 'POST',
        body: formData
    });
    
    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return response.blob();
}
```

## 🔧 **Configuration for Production**

### **Environment Variables** (Set in cPanel Python App)
```bash
ENVIRONMENT=production
DEBUG=False
PORT=8000
```

### **File Permissions**
```bash
# Set in cPanel File Manager
app.py: 644
requirements.txt: 644
public/ folder: 755
uploads/ folder: 755
```

## 🎯 **Alternative: Node.js Deployment**

If you prefer Node.js (I see you have "Setup Node.js App"), I can also create a Node.js version using:
- Express.js framework
- Multer for file uploads
- Sharp or Canvas for image processing
- @tensorflow/tfjs for AI background removal

## 📊 **Testing Your Deployment**

After deployment, test these endpoints:

1. **Homepage**: `https://yourdomain.com/`
2. **API Health**: `https://yourdomain.com/api/health`
3. **Background Removal**: Upload image via website interface
4. **All Pages**: /about, /contact, /privacy, /terms

## 🔍 **Troubleshooting**

### **Common Issues**:
1. **Python Version**: Ensure 3.8+
2. **Dependencies**: Check if all packages installed
3. **File Paths**: Verify upload directory permissions
4. **Memory**: Background removal needs sufficient RAM

### **Logs Location**:
- Check Python app logs in cPanel
- Error logs usually in `/logs/` directory

## 🚀 **Next Steps**

1. **Setup Python App** in your cPanel
2. **Upload files** according to the structure above
3. **Install dependencies** via requirements.txt
4. **Test the application**
5. **Configure SSL** certificate
6. **Submit to search engines**

---

**Your website will have FULL AI functionality with this setup!** 🤖✨

Would you like me to help you with any specific part of the Python app deployment process?
