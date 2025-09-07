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
    description="AI-powered background removal service for ClearBackgrounds.com",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/api/status")
async def api_status():
    """API status endpoint"""
    return {"message": "ClearBackgrounds.com API", "status": "active", "website": "https://clearbackgrounds.com"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "clearbackgrounds.com", "version": "1.0.0"}

@app.post("/remove-background")
async def remove_background(file: UploadFile = File(...)):
    """
    Remove background from uploaded image
    """
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read uploaded file
        contents = await file.read()
        
        # Open image with PIL
        input_image = Image.open(io.BytesIO(contents))
        
        # Convert to RGB if necessary
        if input_image.mode in ("RGBA", "P"):
            input_image = input_image.convert("RGB")
        
        # Remove background using rembg
        output_image = remove(input_image)
        
        # Generate unique filename
        output_filename = f"{uuid.uuid4().hex}.png"
        output_path = UPLOAD_DIR / output_filename
        
        # Save processed image
        output_image.save(output_path, "PNG")
        
        # Return the processed image
        return FileResponse(
            path=output_path,
            media_type="image/png",
            filename=f"removed_bg_{file.filename}",
            headers={"Cache-Control": "no-cache"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

# Clean URL Routes (without .html extensions)
@app.get("/")
async def home():
    """Serve homepage"""
    return FileResponse("../frontend/index.html")

@app.get("/about")
async def about_page():
    """Serve about page"""
    return FileResponse("../frontend/about.html")

@app.get("/contact")
async def contact_page():
    """Serve contact page"""
    return FileResponse("../frontend/contact.html")

@app.get("/privacy")
async def privacy_page():
    """Serve privacy page"""
    return FileResponse("../frontend/privacy.html")

@app.get("/terms")
async def terms_page():
    """Serve terms page"""
    return FileResponse("../frontend/terms.html")

# Static file serving
app.mount("/", StaticFiles(directory="../frontend"), name="static")

@app.on_event("startup")
async def startup_event():
    """Startup event"""
    print("🚀 ClearBackgrounds.com API is starting...")
    print("📁 Upload directory ready")
    print("🤖 AI model loading...")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("🧹 Cleaning up temporary files...")
    # Clean up old files
    for file_path in UPLOAD_DIR.glob("*.png"):
        try:
            file_path.unlink()
        except:
            pass

if __name__ == "__main__":
    print("🎯 Starting ClearBackgrounds.com API")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API docs available at: http://localhost:8000/docs")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
