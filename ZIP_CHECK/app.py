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
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ClearBackgrounds.com API",
    description="AI-powered background removal service for production deployment",
    version="2.0.0",
    docs_url="/api/docs",  # Move docs to /api/docs for security
    redoc_url="/api/redoc"
)

# Configure CORS for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your domain
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Create directories
UPLOAD_DIR = Path("uploads")
PUBLIC_DIR = Path("public")
UPLOAD_DIR.mkdir(exist_ok=True)

# File size limit (5MB)
MAX_FILE_SIZE = 5 * 1024 * 1024

# Allowed file types
ALLOWED_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("🚀 ClearBackgrounds API starting...")
    logger.info("📁 Upload directory ready")
    logger.info("🤖 AI model loading...")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 ClearBackgrounds API shutting down...")

@app.post("/api/remove-background")
async def remove_background(file: UploadFile = File(...)):
    """
    Remove background from uploaded image using AI
    
    Returns:
        PNG image with transparent background
    """
    try:
        # Validate file type
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=400, 
                detail="Invalid file type. Please upload JPG, PNG, or WebP images."
            )
        
        # Check file size
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail="File too large. Maximum size is 5MB."
            )
        
        logger.info(f"Processing image: {file.filename} ({len(contents)} bytes)")
        
        # Process image
        input_image = Image.open(io.BytesIO(contents))
        
        # Convert to RGB if necessary
        if input_image.mode in ("RGBA", "LA", "P"):
            rgb_image = Image.new("RGB", input_image.size, (255, 255, 255))
            if input_image.mode == "P":
                input_image = input_image.convert("RGBA")
            rgb_image.paste(input_image, mask=input_image.split()[-1] if input_image.mode in ("RGBA", "LA") else None)
            input_image = rgb_image
        
        # Remove background using rembg
        output_image = remove(input_image)
        
        # Save processed image
        filename = f"bg_removed_{uuid.uuid4()}.png"
        output_path = UPLOAD_DIR / filename
        
        output_image.save(output_path, "PNG", optimize=True)
        
        logger.info(f"Background removed successfully: {filename}")
        
        # Return processed image
        return FileResponse(
            output_path,
            media_type="image/png",
            filename=filename,
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0"
            }
        )
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Error processing image. Please try again with a different image."
        )
    finally:
        # Clean up uploaded file from memory
        if 'contents' in locals():
            del contents

@app.get("/api/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service": "ClearBackgrounds API",
        "version": "2.0.0",
        "features": ["AI Background Removal", "Image Processing", "PNG Export"]
    }

@app.get("/api/stats")
async def get_stats():
    """Get basic statistics"""
    try:
        upload_count = len(list(UPLOAD_DIR.glob("*.png")))
        return {
            "total_processed": upload_count,
            "status": "operational",
            "supported_formats": ["JPG", "PNG", "WebP"],
            "max_file_size": "5MB"
        }
    except Exception:
        return {"error": "Unable to fetch stats"}

# Cleanup endpoint (optional - for maintenance)
@app.post("/api/cleanup")
async def cleanup_old_files():
    """Remove old processed files (older than 1 hour)"""
    try:
        import time
        current_time = time.time()
        cleaned = 0
        
        for file_path in UPLOAD_DIR.glob("*.png"):
            if current_time - file_path.stat().st_mtime > 3600:  # 1 hour
                file_path.unlink()
                cleaned += 1
        
        logger.info(f"Cleaned up {cleaned} old files")
        return {"cleaned_files": cleaned}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleanup error: {str(e)}")

# Mount static files (frontend) - This should be last
app.mount("/", StaticFiles(directory=PUBLIC_DIR, html=True), name="static")

# Production server configuration
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0")
    
    logger.info(f"🎯 Starting ClearBackgrounds.com API on {host}:{port}")
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=False,  # Disable reload in production
        access_log=True,
        log_level="info"
    )
