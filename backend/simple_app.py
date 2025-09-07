from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from PIL import Image, ImageDraw
import io
import os
import json
from typing import Optional

app = FastAPI(title="ClearBackgrounds.com", description="Professional Background Removal Service")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# Serve CSS and JS files directly
@app.get("/style.css")
async def get_style():
    return FileResponse("../frontend/style.css", media_type="text/css")

@app.get("/script.js")
async def get_script_js():
    return FileResponse("../frontend/script.js", media_type="application/javascript")

# API Routes
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "ClearBackgrounds.com API is running"}

@app.post("/remove-background")
async def remove_background(file: UploadFile = File(...)):
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image
        contents = await file.read()
        
        # Open image with PIL
        input_image = Image.open(io.BytesIO(contents))
        
        # Convert to RGBA if not already
        if input_image.mode != 'RGBA':
            input_image = input_image.convert('RGBA')
        
        # Try to use rembg with error handling
        try:
            # Import rembg here to catch any import errors
            from rembg import remove as rembg_remove
            
            # Remove background using rembg
            output_image = rembg_remove(input_image)
            
        except Exception as e:
            print(f"rembg failed: {e}")
            # Create a simple demo effect - make background transparent based on color similarity
            # This is a very basic approach for demonstration
            data = input_image.load()
            width, height = input_image.size
            
            # Create new image with transparent background
            output_image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            output_data = output_image.load()
            
            # Simple background removal based on corner color (very basic)
            # Get background color from corners
            bg_color = data[0, 0][:3]  # Top-left corner color
            tolerance = 50  # Color tolerance
            
            for y in range(height):
                for x in range(width):
                    pixel = data[x, y]
                    r, g, b = pixel[:3]
                    
                    # Calculate color difference
                    diff = abs(r - bg_color[0]) + abs(g - bg_color[1]) + abs(b - bg_color[2])
                    
                    if diff > tolerance:
                        # Keep the pixel
                        output_data[x, y] = pixel
                    else:
                        # Make it transparent
                        output_data[x, y] = (0, 0, 0, 0)
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        output_image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()
        
        return Response(content=img_byte_arr, media_type="image/png")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.post("/add-background")
async def add_background(
    file: UploadFile = File(...),
    background_type: str = Form(...),
    background_color: Optional[str] = Form(None),
    gradient_color1: Optional[str] = Form(None),
    gradient_color2: Optional[str] = Form(None),
    gradient_direction: Optional[str] = Form("vertical"),
    background_image: Optional[UploadFile] = File(None)
):
    try:
        # Validate main file
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read the foreground image (should be transparent background)
        contents = await file.read()
        foreground = Image.open(io.BytesIO(contents))
        
        # Ensure foreground has transparency
        if foreground.mode != 'RGBA':
            foreground = foreground.convert('RGBA')
        
        width, height = foreground.size
        
        # Create background based on type
        if background_type == "solid":
            # Solid color background
            color = background_color or "#ffffff"
            # Convert hex to RGB
            color = color.lstrip('#')
            rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
            background = Image.new('RGB', (width, height), rgb)
            
        elif background_type == "gradient":
            # Gradient background
            color1 = gradient_color1 or "#ffffff"
            color2 = gradient_color2 or "#000000"
            
            # Convert hex to RGB
            color1 = color1.lstrip('#')
            color2 = color2.lstrip('#')
            rgb1 = tuple(int(color1[i:i+2], 16) for i in (0, 2, 4))
            rgb2 = tuple(int(color2[i:i+2], 16) for i in (0, 2, 4))
            
            background = create_gradient(width, height, rgb1, rgb2, gradient_direction)
            
        elif background_type == "image" and background_image:
            # Custom image background
            bg_contents = await background_image.read()
            background = Image.open(io.BytesIO(bg_contents))
            background = background.resize((width, height), Image.Resampling.LANCZOS)
            if background.mode != 'RGB':
                background = background.convert('RGB')
        else:
            # Default white background
            background = Image.new('RGB', (width, height), (255, 255, 255))
        
        # Composite foreground onto background
        if background.mode != 'RGBA':
            background = background.convert('RGBA')
        
        # Create final image
        final_image = Image.alpha_composite(background, foreground)
        
        # Convert to RGB for JPEG or keep RGBA for PNG
        final_image = final_image.convert('RGB')
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        final_image.save(img_byte_arr, format='JPEG', quality=95)
        img_byte_arr = img_byte_arr.getvalue()
        
        return Response(content=img_byte_arr, media_type="image/jpeg")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding background: {str(e)}")

def create_gradient(width, height, color1, color2, direction="vertical"):
    """Create a gradient background"""
    background = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(background)
    
    if direction == "horizontal":
        for x in range(width):
            ratio = x / width
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            draw.line([(x, 0), (x, height)], fill=(r, g, b))
    else:  # vertical
        for y in range(height):
            ratio = y / height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    return background

# Clean URL Routes for frontend
@app.get("/")
async def home():
    return FileResponse("../frontend/index.html")

@app.get("/about")
async def about():
    return FileResponse("../frontend/about.html")

@app.get("/contact")
async def contact():
    return FileResponse("../frontend/contact.html")

@app.get("/privacy")
async def privacy():
    return FileResponse("../frontend/privacy.html")

@app.get("/terms")
async def terms():
    return FileResponse("../frontend/terms.html")

if __name__ == "__main__":
    import uvicorn
    print("🎯 Starting ClearBackgrounds.com Simple API")
    print("📍 Server will be available at: http://localhost:8001")
    print("📚 API docs available at: http://localhost:8001/docs")
    uvicorn.run(app, host="0.0.0.0", port=8001)
