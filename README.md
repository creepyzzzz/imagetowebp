
<div align="center">

```
 ██╗    ██╗███████╗██████╗ ██████╗ 
 ██║    ██║██╔════╝██╔══██╗██╔══██╗
 ██║ █╗ ██║█████╗  ██████╔╝██████╔╝
 ██║███╗██║██╔══╝  ██╔══██╗██╔═══╝ 
 ╚███╔███╔╝███████╗██████╔╝██║     
  ╚══╝╚══╝ ╚══════╝╚═════╝ ╚═╝     
```

# 🚀 Ultimate WebP Converter (v2.0)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg?style=for-the-badge)](https://github.com/creepyzzzz/imagetowebp)
[![Platform](https://img.shields.io/badge/Platform-Windows%20|%20Linux%20|%20MacOS-lightgrey.svg?style=for-the-badge)](https://github.com/creepyzzzz/imagetowebp)

**The most intelligent, interactive, and beautiful CLI tool for optimizing your images.**
*Convert any format to WebP with precise size control.*

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Presets](#-quality-presets) • [Troubleshooting](#-troubleshooting)

</div>

---

## ✨ Features

This isn't just another converter. It's a **smart optimization engine**.

| Feature | Magic Inside 🔮 |
|:-------|:---------------|
| **🎨 Beautiful CLI** | stunning interactive terminal UI with vibrant colors and progress bars. |
| **🧠 Smart Optimization** | Automatically finds the best quality to fit your target file size. |
| **🎯 Precision Control** | Define exact size ranges (e.g., "100-200KB") and let the algorithm do the work. |
| **✨ Intelligent Lossless** | Auto-switches to Lossless mode when it yields better quality *and* size. |
| **📐 Adaptive Resizing** | Smartly downscales dimensions only when necessary to meet your size goals. |
| **📂 Batch Power** | Process entire folders with thousands of images in seconds. |
| **📊 Detailed Analytics** | Get clear reports on space saved, quality used, and conversion success rates. |

## 📦 Installation

Zero setup required. Just run it.

```bash
# Clone the magic
git clone https://github.com/creepyzzzz/imagetowebp.git

# Enter the realm
cd imagetowebp

# Summon the converter (dependencies auto-install!)
python convert_to_webp.py
```

> **Note:** The script will automatically install `Pillow` and `colorama` if they are missing.

## 🚀 Usage

### 🎮 Interactive Mode (The Best Experience)

Simply run the script to launch the interactive wizard:

```bash
python convert_to_webp.py
```

Follow the beautiful prompts to:
1.  **Select a Source Folder** 📂
2.  **Pick Your Images** (All or specific ones) 🖼️
3.  **Choose a Quality Preset** (or set custom size) 📏
4.  **Watch the Magic Happen** ✨

### ⚡ Quick Mode (For Power Users)

Command-line arguments for automation scripts:

```bash
# Convert a single file
python convert_to_webp.py image.png

# Convert a folder
python convert_to_webp.py ./my_images --batch

# Target specific size (100KB - 200KB)
python convert_to_webp.py huge_photo.jpg --size 100-200

# Max size constraint only
python convert_to_webp.py huge_photo.jpg --size 500
```

## 💎 Quality Presets

Don't want to guess numbers? Use our tuned presets:

| # | Preset | Target Size | Perfect For... |
|:-:|:-------|:------------|:---------------|
| **1** | **WEB** | < 100 KB | Ultra-fast loading websites & icons |
| **2** | **SOCIAL** | 100 - 200 KB | Instagram, Discord, Twitter uploads |
| **3** | **STANDARD**| < 200 KB | General usage, emails, docs |
| **4** | **HIGH** | 200 - 500 KB | Hero images, wallpapers, blog posts |
| **5** | **ULTRA** | 500 KB - 1 MB| Photography portfolios, print |
| **6** | **LOSSLESS**| Max Quality | archiving, pixel art, screenshots |

## 📂 Project Structure

```bash
imagetowebp/
├── 📄 convert_to_webp.py    # The Brain (Main Script)
├── 📄 README.md             # The Map (You are here)
├── 📂 .gitignore            # The Shield (Keeps junk out)
├── 📂 my_photos/            # (Example) Your source images
└── 📂 webp_converted/       # (Generated) Your optimized results
```

## 🐛 Troubleshooting

**"I don't see colors!"**
> Windows CMD sometimes needs help. Try using PowerShell or Windows Terminal.

**"HEIC files aren't working!"**
> Standard Pillow doesn't support HEIC. Run: `pip install pillow-heif`

**"My image is still too big!"**
> Try enabling "Auto Resize" in the menu. Some 4K images physically can't be compressed to 50KB without resizing.

---

<div align="center">

**Made with ❤️ for pixels everywhere.**

[Report Bug](https://github.com/creepyzzzz/imagetowebp/issues) • [Request Feature](https://github.com/creepyzzzz/imagetowebp/issues)

</div>
