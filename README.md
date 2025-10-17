# ReadAllComics-to-PDF-Downloader (2025 Edition)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

A modern Comic Downloader that allows users to download comics from [ReadAllComics](https://readallcomics.com) and convert them into PDF format for easy reading. This updated version includes **Cloudflare bypass**, improved error handling, and a better user interface.

## 🆕 What's New in 2025 Edition

This is an updated fork of [m4xy07's ReadAllComics-to-PDF-Downloader](https://github.com/m4xy07/ReadAllComics-to-PDF-Downloader), enhanced to work in 2025 with the following improvements:

- ✅ **Cloudflare Bypass**: Uses `cloudscraper` to bypass Cloudflare protection
- ✅ **Multiple Selector Support**: Automatically tries different CSS selectors to find comic images
- ✅ **Better Error Handling**: Clear error messages with debugging information
- ✅ **Improved UI**: Enhanced interface with real-time progress updates
- ✅ **Auto-Reset**: Form resets after download completion for consecutive downloads
- ✅ **Better Logging**: Detailed console output for troubleshooting
- ✅ **URL Validation**: Validates ReadAllComics URLs before processing

## 📋 Features

- Download comics from ReadAllComics.com
- Automatic banner removal and image cropping
- Real-time download progress via WebSocket
- Convert multiple comic pages into a single PDF
- Automatic file cleanup after 15 minutes
- Support for landscape-oriented pages
- Modern, responsive web interface

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/lucascunha/ReadAllComics-to-PDF-Downloader.git
cd ReadAllComics-to-PDF-Downloader
```

2. **Create a virtual environment (recommended)**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python main.py
```

5. **Open your browser**
Navigate to `http://localhost:5000`

## 📦 Requirements

```txt
Flask==3.0.0
flask-socketio==5.3.5
gevent==23.9.1
gevent-websocket==0.10.1
apscheduler==3.10.4
beautifulsoup4==4.12.2
cloudscraper==1.2.71
Pillow==10.1.0
fpdf==1.7.2
```

## 🎯 How to Use

1. **Find a comic on ReadAllComics.com**
   - Go to https://readallcomics.com
   - Search for your desired comic
   - Open the reading page (not the comic info page)

2. **Copy the URL**
   - The URL should look like: `https://readallcomics.com/comic-name-001-2024/`
   - Make sure you're on the reading page with the comic images

3. **Paste in the app**
   - URL: Paste the comic URL
   - Name: Enter a name for your PDF file

4. **Download**
   - Click "Baixar Comic" and wait for the process to complete
   - The PDF will automatically download when ready

### ✅ Valid URL Examples
```
✓ https://readallcomics.com/absolute-batman-001-2024/
✓ https://readallcomics.com/detective-comics-v1-1090-2024/
✓ https://readallcomics.com/action-comics-v1-1060-2024/
```

### ❌ Invalid URLs
```
✗ https://readallcomics.com/ (homepage)
✗ https://readallcomics.com/category/publisher/dc-comics/ (category page)
✗ Other comic sites
```

## 🖥️ Production Deployment

> ⚠️ **Note**: The VPS deployment instructions below are adapted from the [original project](https://github.com/m4xy07/ReadAllComics-to-PDF-Downloader#hosting) but have **not been tested** with this 2025 edition. The gevent/WebSocket configuration may require adjustments for production environments.
> 
> If you successfully deploy this version to production, please consider opening an issue or PR with your working configuration to help other users! 🙏

For detailed VPS hosting instructions, please refer to the [original project's documentation](https://github.com/m4xy07/ReadAllComics-to-PDF-Downloader#hosting), keeping in mind you may need to adjust for the new dependencies (especially `cloudscraper`).

### General Deployment Considerations

When deploying to production, consider:

- **Dependencies**: Ensure `cloudscraper` and all requirements are installed
- **WebSocket Support**: The app uses gevent with WebSockets - your reverse proxy must support WebSocket upgrades
- **Resource Usage**: Comic downloads can be memory-intensive; monitor server resources
- **Rate Limiting**: Consider implementing rate limiting to avoid overloading ReadAllComics.com
- **Security**: Run with appropriate permissions and consider firewall rules
- **SSL/HTTPS**: Recommended for production deployments

### Community Contributions Welcome

If you successfully deploy this version to production (VPS, Docker, cloud platforms, etc.), please share your configuration by:
1. Opening an issue with your setup details
2. Submitting a PR with deployment documentation
3. Creating a deployment guide in the wiki

Your contributions will help other users! 🌟

## 🐛 Troubleshooting

### "Error! Unable to find comic"

**Causes:**
- Invalid URL (not a reading page)
- Site structure changed
- Cloudflare blocking (rare with cloudscraper)

**Solutions:**
1. Verify the URL is a reading page with comic images
2. Check if the comic exists on the site
3. Look at the debug HTML file created: `debug_[comic-name].html`

### "404 Not Found"

**Causes:**
- Wrong URL format
- Comic doesn't exist
- Typo in URL

**Solutions:**
1. Copy URL directly from browser address bar
2. Verify the comic exists by accessing it in a browser

### Images not downloading

**Causes:**
- Network issues
- Cloudflare rate limiting
- CDN issues

**Solutions:**
1. Wait a few minutes and try again
2. Check your internet connection
3. Try a different comic first

### Application won't start

**Causes:**
- Missing dependencies
- Port 5000 already in use

**Solutions:**
```bash
# Check if port is in use
sudo lsof -i :5000

# Install missing dependencies
pip install -r requirements.txt

# Try a different port (edit main.py)
```

## 🔧 Configuration

### Change PDF Dimensions

Edit `rad.py`:
```python
PDF_H = 300  # Height in mm
PDF_W = 200  # Width in mm
```

### Change File Retention Time

Edit `main.py`:
```python
scheduler.add_job(
    func=delete_file, 
    args=[pdf_path], 
    trigger="interval", 
    seconds=900  # Change to desired seconds (900 = 15 minutes)
)
```

### Enable Debug Mode

Edit `rad.py`:
```python
DEBUG = True  # Shows detailed logs
```

## 📁 Project Structure

```
ReadAllComics-to-PDF-Downloader/
├── main.py              # Flask application & routes
├── rad.py               # Core download & PDF conversion logic
├── requirements.txt     # Python dependencies
├── templates/
│   └── index.html      # Web interface
├── status/
│   └── status.py       # Status enum for progress tracking
├── imgs/               # Temporary image storage (auto-created)
├── pdfs/               # Generated PDFs (auto-created)
└── README.md           # This file
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## ⚖️ Legal Disclaimer

This tool is for **personal use only**. Please:
- Respect copyright laws in your country
- Only download comics you have the right to access
- Support comic creators by purchasing official releases
- Comply with ReadAllComics.com's terms of service

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Credits & Acknowledgments

This project builds upon the excellent work of others:

- **[m4xy07](https://github.com/m4xy07)** - Original [ReadAllComics-to-PDF-Downloader](https://github.com/m4xy07/ReadAllComics-to-PDF-Downloader) project. This 2025 edition is an updated fork of their work, adapted to overcome Cloudflare protection and site structure changes encountered in 2025.

- **[Nighmared](https://github.com/Nighmared)** - Original [RAD](https://github.com/Nighmared/RAD) project that inspired the core functionality.

Special thanks to both developers for creating the foundation that made this project possible! 💖

## 📞 Support

If you encounter issues:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Look at existing [Issues](https://github.com/lucascunha/ReadAllComics-to-PDF-Downloader/issues)
3. Open a new issue with:
   - Error message
   - URL you tried to download
   - Console output
   - Debug HTML file (if generated)

## 🌟 Star History

If this project helped you, please consider giving it a ⭐ on GitHub!

---

**Made with ❤️ for comic lovers**

*Updated for 2025 - Now with Cloudflare bypass and enhanced reliability*
