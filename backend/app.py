from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import uvicorn
import os
import io
import hashlib
import jwt
from datetime import datetime, timedelta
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

# Admin Configuration
SECRET_KEY = "clearbackgrounds_admin_secret_key_2025_secure"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 hours

# Admin credentials (in production, use environment variables and hashed passwords)
ADMIN_EMAIL = "amitranjanmaurya14@gmail.com"
ADMIN_PASSWORD_HASH = hashlib.sha256("RanjanAmit@Maurya".encode()).hexdigest()

# Security
security = HTTPBearer()

# Pydantic models
class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

class BlogPost(BaseModel):
    title: str
    content: str
    excerpt: str
    category: str
    tags: str
    status: str = "draft"
    meta_title: str = ""
    meta_description: str = ""
    meta_keywords: str = ""
    featured_image: str = ""

# Blog posts storage (in production, use a database)
blog_posts = []

# Authentication functions
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_password(plain_password: str, hashed_password: str):
    return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password

def authenticate_admin(email: str, password: str):
    if email == ADMIN_EMAIL and verify_password(password, ADMIN_PASSWORD_HASH):
        return {"email": email}
    return None

async def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None or email != ADMIN_EMAIL:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return {"email": email}
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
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

# Admin Authentication Routes
@app.post("/api/admin/login", response_model=TokenResponse)
async def admin_login(login_data: LoginRequest):
    admin = authenticate_admin(login_data.email, login_data.password)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    access_token = create_access_token(
        data={"sub": admin["email"]}
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.get("/api/admin/verify")
async def verify_admin_token(admin=Depends(get_current_admin)):
    return {"status": "valid", "email": admin["email"]}

# Blog Management Routes
@app.get("/api/admin/posts")
async def get_blog_posts(admin=Depends(get_current_admin)):
    return {"posts": blog_posts}

@app.post("/api/admin/posts")
async def create_blog_post(post: BlogPost, admin=Depends(get_current_admin)):
    post_data = post.dict()
    post_data["id"] = str(uuid.uuid4())
    post_data["author"] = admin["email"]
    post_data["created_at"] = datetime.utcnow().isoformat()
    post_data["updated_at"] = datetime.utcnow().isoformat()
    
    blog_posts.append(post_data)
    return {"status": "success", "post": post_data}

@app.put("/api/admin/posts/{post_id}")
async def update_blog_post(post_id: str, post: BlogPost, admin=Depends(get_current_admin)):
    for i, existing_post in enumerate(blog_posts):
        if existing_post["id"] == post_id:
            post_data = post.dict()
            post_data["id"] = post_id
            post_data["author"] = existing_post["author"]
            post_data["created_at"] = existing_post["created_at"]
            post_data["updated_at"] = datetime.utcnow().isoformat()
            
            blog_posts[i] = post_data
            return {"status": "success", "post": post_data}
    
    raise HTTPException(status_code=404, detail="Post not found")

@app.delete("/api/admin/posts/{post_id}")
async def delete_blog_post(post_id: str, admin=Depends(get_current_admin)):
    for i, post in enumerate(blog_posts):
        if post["id"] == post_id:
            deleted_post = blog_posts.pop(i)
            return {"status": "success", "deleted_post": deleted_post}
    
    raise HTTPException(status_code=404, detail="Post not found")

@app.get("/api/admin/stats")
async def get_admin_stats(admin=Depends(get_current_admin)):
    return {
        "total_posts": len(blog_posts),
        "published_posts": len([p for p in blog_posts if p["status"] == "published"]),
        "draft_posts": len([p for p in blog_posts if p["status"] == "draft"]),
        "total_views": 1234,  # This would come from analytics
        "total_visitors": 567,  # This would come from analytics
        "images_processed": 8902  # This would come from usage statistics
    }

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

@app.get("/blog")
async def blog_page():
    """Serve blog page"""
    return FileResponse("../frontend/blog.html")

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

@app.get("/blog/admin-login")
async def admin_login_page():
    """Serve custom admin login page"""
    return FileResponse("../frontend/admin.html")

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
