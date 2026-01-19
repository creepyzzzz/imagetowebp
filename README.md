# 🖼️ Advanced Image to WebP Converter

A powerful, interactive Python CLI tool that converts any image format to WebP with size optimization.

## ✨ Features

| Feature | Description |
|---------|-------------|
| **Interactive Mode** | Beautiful CLI with folder browsing and menus |
| **Folder Selection** | Automatically lists folders with images in root directory |
| **Batch or Selective** | Convert all images or pick specific ones |
| **Custom Size Limit** | Set your own max file size (default: 200KB) |
| **Smart Compression** | Binary search finds optimal quality |
| **Auto Resize** | Automatically resizes if needed to meet size limit |
| **Custom Resize** | Set custom max width for all images |
| **Progress Bar** | Visual progress during conversion |
| **Detailed Reports** | See before/after sizes, savings, and more |
| **Quick Mode** | Command-line arguments for automation |

## 📦 Installation

1. Make sure you have **Python 3.6+** installed
2. Run the script - it will auto-install dependencies!

```bash
python convert_to_webp.py
```

## 🚀 Usage

### Interactive Mode (Recommended)

Just run the script without any arguments:

```bash
python convert_to_webp.py
```

The interactive flow:
1. **Select a folder** from the list of folders in root directory
2. **Choose images** - Convert all or pick specific ones
3. **Set size limit** - Enter max file size in KB
4. **Resize options** - Auto, keep original, or custom width
5. **Output folder** - Use default or custom name
6. **Confirm** and watch the magic happen!

### Quick Mode (Command Line)

For automation and scripting:

```bash
# Single file
python convert_to_webp.py path/to/image.png

# Batch convert folder
python convert_to_webp.py path/to/folder --batch

# Custom size limit
python convert_to_webp.py path/to/image.png --size 100
```

## 📂 Folder Structure

```
imagetowebp/
├── convert_to_webp.py      # The main script
├── README.md               # This file
├── your_images_folder/     # Put your source images here
│   ├── photo1.png
│   ├── photo2.jpg
│   └── ...
└── webp_converted/         # Output folder (auto-created)
    ├── photo1.webp
    ├── photo2.webp
    └── ...
```

## 🖼️ Supported Formats

| Format | Extensions |
|--------|------------|
| PNG | .png |
| JPEG | .jpg, .jpeg |
| GIF | .gif |
| BMP | .bmp |
| TIFF | .tiff, .tif |
| ICO | .ico |
| WebP | .webp |
| HEIC | .heic, .heif |

## ⚙️ Options Explained

### Size Limit
The maximum file size in KB for the output WebP. The script will:
1. Try maximum quality first
2. Use binary search to find optimal quality
3. Resize if quality reduction isn't enough

### Resize Options
- **Auto** (Default): Only resizes if cannot meet size limit
- **Keep Original**: Never resizes, may exceed size limit
- **Custom Width**: Resize all images to specified max width

### Output Folder
- Default: `webp_converted/`
- Files keep their original names with `.webp` extension
- Created in the same directory as the script

## 📊 Conversion Report

After conversion, you'll see:
- Total images processed
- Success/failure count
- Original vs final size
- Space saved (KB and %)
- Time elapsed
- Details for each file

## 💡 Tips

1. **Organize images into folders** before running the script
2. **Use 200KB** for web-optimized images
3. **Use 500KB+** for high-quality photos
4. **Use auto-resize** for guaranteed size compliance
5. **Run in quick mode** for automation/scripts

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| No folders shown | Add folders with images to the script directory |
| Import error | Run `pip install Pillow` manually |
| File too large | Enable auto-resize or reduce size limit |
| HEIC not working | Install `pip install pillow-heif` |

## 📝 License

MIT License - Free to use and modify!

---

Made with ❤️ for efficient image optimization
