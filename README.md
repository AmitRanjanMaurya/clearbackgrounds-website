# ClearBackgrounds.com

Professional AI-powered background removal tool. Fast, accurate, and completely free to use.

## Website: https://clearbackgrounds.com

## Features

- 🎯 **AI-Powered Background Removal** - Advanced machine learning algorithms
- 🖱️ **Drag & Drop Interface** - Simple and intuitive user experience
- 📱 **Responsive Design** - Works on all devices
- ⚡ **Real-time Processing** - Fast image processing
- 📥 **Easy Download** - One-click download of processed images
- 🔒 **Privacy First** - Images are not stored permanently
- 💯 **100% Free** - No subscriptions or hidden costs

## Technology Stack

- **Backend**: Python FastAPI
- **Frontend**: HTML5, CSS3, JavaScript
- **AI Library**: rembg (Remove Background)
- **Image Processing**: Pillow (PIL)

## Project Structure

```
clearbackgrounds.com/
├── backend/
│   ├── app.py              # FastAPI application
│   ├── requirements.txt    # Python dependencies
│   └── uploads/           # Temporary image storage
├── frontend/
│   ├── index.html         # Main webpage
│   ├── about.html         # About page
│   ├── privacy.html       # Privacy policy
│   ├── terms.html         # Terms of service
│   ├── contact.html       # Contact page
│   ├── style.css          # Styling
│   └── script.js          # JavaScript functionality
├── README.md              # This file
└── .github/
    └── copilot-instructions.md
```

## Quick Start

1. Install Python dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. Start the backend server:
   ```bash
   python app.py
   ```

3. Open frontend:
   - Open `frontend/index.html` in your browser
   - Or serve it with a local server

## Usage

1. Drag and drop an image onto the upload area
2. Wait for the AI to process your image
3. Download the result with transparent background

## API Endpoints

- `POST /remove-background` - Upload image and get processed result
- `GET /health` - Health check endpoint
- `GET /` - API information and status

## Contact

- **Website:** https://clearbackgrounds.com
- **Support:** support@clearbackgrounds.com
- **General:** info@clearbackgrounds.com
- **Issues:** bugs@clearbackgrounds.com

## Requirements

- Python 3.7+
- Modern web browser with JavaScript enabled

## License

MIT License - Feel free to use for personal and commercial projects.
