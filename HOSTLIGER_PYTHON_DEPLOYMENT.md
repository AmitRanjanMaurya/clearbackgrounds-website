# 🚀 ClearBackgrounds.com - Hostliger cPanel Deployment Guide

## 📋 Pre-Deployment Checklist

### ✅ Required Files Ready:
- [x] Frontend files (HTML, CSS, JS)
- [x] Backend API (`app_production.py`)
- [x] Requirements (`requirements_production.txt`)
- [x] Configuration files

### ✅ Account Requirements:
- [x] Hostliger account with Python support
- [x] cPanel access
- [x] Domain configured

---

## 🎯 Step-by-Step Deployment Process

### Step 1: Prepare File Structure
Create this exact structure locally:

```
ClearBackgrounds/
├── public/                 # Frontend files
│   ├── index.html
│   ├── about.html
│   ├── contact.html
│   ├── privacy.html
│   ├── terms.html
│   ├── admin.html
│   ├── 404.html
│   ├── 500.html
│   ├── style.css
│   ├── script.js
│   ├── robots.txt
│   ├── sitemap.xml
│   ├── site.webmanifest
│   └── browserconfig.xml
├── app.py                  # Rename app_production.py to app.py
├── requirements.txt        # Rename requirements_production.txt
├── uploads/               # Create empty directory
└── passenger_wsgi.py      # Will create this
```

### Step 2: Create passenger_wsgi.py
```python
#!/usr/bin/python3
import sys
import os

# Add your project directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

from app import app as application

if __name__ == "__main__":
    application.run()
```

### Step 3: Login to Hostliger cPanel

1. **Access cPanel:**
   - Go to your Hostliger client area
   - Click on "Manage" for your hosting account
   - Click "cPanel Login"

2. **Navigate to Python Apps:**
   - In cPanel, find "Software" section
   - Click "Setup Python App"

### Step 4: Configure Python Application

1. **Create New Python App:**
   - Click "Create Application"
   - Select Python version: `3.9` or higher
   - Application root: `/public_html` (or your domain folder)
   - Application URL: Leave blank for main domain
   - Application startup file: `passenger_wsgi.py`
   - Application Entry point: `application`

2. **Configuration Settings:**
   ```
   Python version: 3.9+
   App directory: /public_html
   App URI: (leave empty for main domain)
   Startup file: passenger_wsgi.py
   ```

### Step 5: Upload Files via File Manager

1. **Access File Manager:**
   - In cPanel, go to "Files" → "File Manager"
   - Navigate to `public_html` directory

2. **Upload Project Files:**
   - Upload all files maintaining the structure above
   - Ensure `passenger_wsgi.py` is in the root
   - Ensure `public/` folder contains all frontend files

3. **Set Permissions:**
   - Select all Python files
   - Right-click → "Permissions"
   - Set to `755` for directories
   - Set to `644` for files

### Step 6: Install Dependencies

1. **Return to Python App:**
   - Go back to "Setup Python App"
   - Click on your application name

2. **Install Packages:**
   - In the terminal section, run:
   ```bash
   pip install -r requirements.txt
   ```
   - Wait for installation to complete

### Step 7: Environment Configuration

1. **Set Environment Variables:**
   - In Python App settings
   - Add environment variables:
   ```
   PYTHONPATH=/home/yourusername/public_html
   HOST=0.0.0.0
   PORT=8000
   ```

2. **Update Startup Configuration:**
   - Ensure startup file points to `passenger_wsgi.py`
   - Restart the application

### Step 8: Test Deployment

1. **Check Application Status:**
   - In Python App panel, status should show "Running"
   - Check the logs for any errors

2. **Test Website:**
   - Visit your domain: `https://yourdomain.com`
   - Test image upload functionality
   - Verify API endpoints work

3. **Test API Endpoints:**
   - Health check: `https://yourdomain.com/api/health`
   - Stats: `https://yourdomain.com/api/stats`

---

## 🔧 Troubleshooting Guide

### Common Issues:

**1. Application Won't Start:**
- Check Python version compatibility
- Verify passenger_wsgi.py syntax
- Check file permissions
- Review error logs in Python App panel

**2. Import Errors:**
- Ensure all dependencies in requirements.txt
- Check PYTHONPATH environment variable
- Verify file structure matches exactly

**3. Frontend Not Loading:**
- Ensure `public/` directory contains all files
- Check static file mounting in app.py
- Verify file permissions (644 for files, 755 for dirs)

**4. Image Upload Fails:**
- Check `uploads/` directory exists and is writable
- Verify file size limits in hosting account
- Check disk space usage

**5. Slow Performance:**
- Consider upgrading hosting plan
- Optimize image processing
- Enable caching in frontend

### Useful Commands:
```bash
# Check Python version
python --version

# Install specific package
pip install package_name

# Check installed packages
pip list

# View application logs
tail -f logs/error.log
```

---

## 🔒 Security Recommendations

1. **Environment Variables:**
   - Set SECRET_KEY for production
   - Configure CORS for your domain only

2. **File Security:**
   - Regular cleanup of uploaded files
   - Implement rate limiting
   - Add input validation

3. **Monitoring:**
   - Set up error logging
   - Monitor disk usage
   - Track API usage

---

## 📈 Performance Optimization

1. **Caching:**
   - Enable browser caching
   - Implement CDN for static files

2. **Image Optimization:**
   - Compress uploaded images
   - Optimize output format

3. **Server Configuration:**
   - Use production WSGI server
   - Configure proper timeouts

---

## ✅ Post-Deployment Checklist

- [ ] Website loads correctly
- [ ] Image upload works
- [ ] Background removal functions
- [ ] All pages accessible
- [ ] API endpoints respond
- [ ] Error pages work
- [ ] SSL certificate active
- [ ] Analytics configured
- [ ] Backup system in place

---

## 🆘 Support Resources

- **Hostliger Support:** Submit ticket in client area
- **Python Documentation:** https://docs.python.org/
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **Common Issues:** Check error logs first

---

## 📞 Quick Help

If you encounter issues:
1. Check cPanel error logs
2. Verify file permissions
3. Test API endpoints individually
4. Review Python App status
5. Contact Hostliger support if needed

**Your website should be live at:** `https://yourdomain.com`

🎉 **Congratulations!** Your AI-powered background removal website is now live on Hostliger!
