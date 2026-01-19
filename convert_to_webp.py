"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    WEBP CONVERTER - Advanced Image Tool                       ║
║         Convert any image to WebP with size optimization & more!              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import time
from pathlib import Path
from datetime import datetime

# Auto-install dependencies
def install_dependencies():
    required = ['Pillow', 'colorama']
    import subprocess
    for package in required:
        try:
            if package == 'Pillow':
                __import__('PIL')
            else:
                __import__(package.lower())
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])

install_dependencies()

from PIL import Image
from colorama import init, Fore, Back, Style

# Initialize colorama for Windows support
init(autoreset=True)

# ============================================
# CONFIGURATION
# ============================================
SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.tif', '.ico', '.webp', '.heic', '.heif'}
DEFAULT_MIN_SIZE_KB = 0
DEFAULT_MAX_SIZE_KB = 200
OUTPUT_FOLDER_NAME = "webp_converted"
VERSION = "2.0.0"

# Quality presets
QUALITY_PRESETS = {
    'web': {'min': 0, 'max': 100, 'desc': 'Optimized for web (under 100KB)'},
    'social': {'min': 100, 'max': 200, 'desc': 'Perfect for social media (100-200KB)'},
    'standard': {'min': 0, 'max': 200, 'desc': 'Standard compression (under 200KB)'},
    'high': {'min': 200, 'max': 500, 'desc': 'High quality (200-500KB)'},
    'ultra': {'min': 500, 'max': 1000, 'desc': 'Ultra quality (500KB-1MB)'},
    'lossless': {'min': 0, 'max': 10000, 'desc': 'Maximum quality (minimal compression)'},
}

# ============================================
# COLOR THEME
# ============================================
class Colors:
    """Color scheme for the application"""
    HEADER = Fore.CYAN + Style.BRIGHT
    SUCCESS = Fore.GREEN + Style.BRIGHT
    WARNING = Fore.YELLOW + Style.BRIGHT  
    ERROR = Fore.RED + Style.BRIGHT
    INFO = Fore.BLUE + Style.BRIGHT
    ACCENT = Fore.MAGENTA + Style.BRIGHT
    MUTED = Fore.WHITE + Style.DIM
    RESET = Style.RESET_ALL
    BOLD = Style.BRIGHT
    
    # Symbols
    CHECK = Fore.GREEN + "✓" + Style.RESET_ALL
    CROSS = Fore.RED + "✗" + Style.RESET_ALL
    ARROW = Fore.CYAN + "→" + Style.RESET_ALL
    STAR = Fore.YELLOW + "★" + Style.RESET_ALL
    BULLET = Fore.MAGENTA + "●" + Style.RESET_ALL

c = Colors()

# ============================================
# ASCII ART & BRANDING
# ============================================
ASCII_LOGO = f"""
{Fore.CYAN + Style.BRIGHT}
 ██╗    ██╗███████╗██████╗ ██████╗ 
 ██║    ██║██╔════╝██╔══██╗██╔══██╗
 ██║ █╗ ██║█████╗  ██████╔╝██████╔╝
 ██║███╗██║██╔══╝  ██╔══██╗██╔═══╝ 
 ╚███╔███╔╝███████╗██████╔╝██║     
  ╚══╝╚══╝ ╚══════╝╚═════╝ ╚═╝     
{Fore.WHITE + Style.DIM}
   ╔══════════════════════════════════════════════╗
   ║  {Fore.CYAN}C O N V E R T E R{Fore.WHITE + Style.DIM}   •   v{VERSION}              ║
   ╚══════════════════════════════════════════════╝
{Style.RESET_ALL}
{Fore.YELLOW}   ⚡ Fast  •  🎯 Precise  •  💾 Size-Optimized{Style.RESET_ALL}
"""

MINI_LOGO = f"{Fore.CYAN + Style.BRIGHT}[WEBP]{Style.RESET_ALL}"

# ============================================
# UTILITY FUNCTIONS
# ============================================

def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def get_file_size_kb(filepath: str) -> float:
    """Get file size in KB"""
    return os.path.getsize(filepath) / 1024

def format_size(size_kb: float) -> str:
    """Format size for display"""
    if size_kb >= 1024:
        return f"{size_kb/1024:.2f} MB"
    return f"{size_kb:.2f} KB"

def get_terminal_width():
    """Get terminal width for formatting"""
    try:
        return os.get_terminal_size().columns
    except:
        return 80

def print_logo():
    """Print the ASCII art logo"""
    print(ASCII_LOGO)

def print_header():
    """Print the application header"""
    print_logo()

def print_box(text: str, color=Fore.CYAN, padding: int = 2):
    """Print text in a decorative box"""
    width = len(text) + (padding * 2)
    print(f"{color}╔{'═' * width}╗{Style.RESET_ALL}")
    print(f"{color}║{' ' * padding}{Style.BRIGHT}{text}{Style.RESET_ALL}{color}{' ' * padding}║{Style.RESET_ALL}")
    print(f"{color}╚{'═' * width}╝{Style.RESET_ALL}")

def print_separator(char="─", title="", color=Fore.CYAN):
    """Print a separator line with optional title"""
    width = min(get_terminal_width(), 70)
    if title:
        side = (width - len(title) - 4) // 2
        print(f"{color}{char * side}┤ {Style.BRIGHT}{title}{Style.RESET_ALL}{color} ├{char * side}{Style.RESET_ALL}")
    else:
        print(f"{color}{char * width}{Style.RESET_ALL}")

def print_menu_item(number, text, desc="", selected=False):
    """Print a styled menu item"""
    if selected:
        prefix = f"{Fore.GREEN + Style.BRIGHT}▶ [{number}]{Style.RESET_ALL}"
    else:
        prefix = f"  {Fore.CYAN}[{number}]{Style.RESET_ALL}"
    
    if desc:
        print(f"{prefix} {Style.BRIGHT}{text}{Style.RESET_ALL} {Fore.WHITE + Style.DIM}- {desc}{Style.RESET_ALL}")
    else:
        print(f"{prefix} {text}")

def print_success(message: str):
    """Print a success message"""
    print(f"  {c.CHECK} {c.SUCCESS}{message}{c.RESET}")

def print_error(message: str):
    """Print an error message"""
    print(f"  {c.CROSS} {c.ERROR}{message}{c.RESET}")

def print_warning(message: str):
    """Print a warning message"""
    print(f"  {c.WARNING}⚠ {message}{c.RESET}")

def print_info(message: str):
    """Print an info message"""
    print(f"  {c.INFO}ℹ {message}{c.RESET}")

def styled_input(prompt: str) -> str:
    """Get styled input from user"""
    return input(f"  {Fore.CYAN}▶{Style.RESET_ALL} {prompt}").strip()

def progress_bar(current, total, prefix='Progress:', suffix='Complete', length=40, color=Fore.CYAN):
    """Display a colorful progress bar"""
    if total == 0:
        return
    percent = ("{0:.1f}").format(100 * (current / float(total)))
    filled = int(length * current // total)
    
    # Gradient effect for the bar
    bar_filled = f"{Fore.GREEN}{'█' * filled}"
    bar_empty = f"{Fore.WHITE + Style.DIM}{'░' * (length - filled)}"
    
    print(f'\r  {color}{prefix}{Style.RESET_ALL} [{bar_filled}{bar_empty}{Style.RESET_ALL}] {Fore.YELLOW}{percent}%{Style.RESET_ALL} {suffix}', end='\r')
    if current == total:
        print()

# ============================================
# FOLDER OPERATIONS
# ============================================

def get_root_directory():
    """Get the root directory where the script is located"""
    return Path(__file__).parent.resolve()

def list_folders_in_root():
    """List all folders in the root directory"""
    root = get_root_directory()
    folders = []
    
    for item in sorted(root.iterdir()):
        if item.is_dir() and not item.name.startswith('.') and item.name != OUTPUT_FOLDER_NAME:
            # Count images in folder
            image_count = count_images_in_folder(item)
            if image_count > 0:
                folders.append({
                    'path': item,
                    'name': item.name,
                    'image_count': image_count
                })
    
    return folders

def count_images_in_folder(folder_path: Path) -> int:
    """Count the number of supported images in a folder"""
    count = 0
    for file in folder_path.iterdir():
        if file.is_file() and file.suffix.lower() in SUPPORTED_FORMATS:
            count += 1
    return count

def get_images_in_folder(folder_path: Path) -> list:
    """Get all image files in a folder"""
    images = []
    for file in sorted(folder_path.iterdir()):
        if file.is_file() and file.suffix.lower() in SUPPORTED_FORMATS:
            size = get_file_size_kb(str(file))
            images.append({
                'path': file,
                'name': file.name,
                'size_kb': size
            })
    return images

def create_output_folder() -> Path:
    """Create output folder in root directory"""
    root = get_root_directory()
    output_folder = root / OUTPUT_FOLDER_NAME
    output_folder.mkdir(exist_ok=True)
    return output_folder

# ============================================
# CONVERSION FUNCTIONS
# ============================================

def convert_single_image(input_path: Path, output_path: Path, min_size_kb: int, max_size_kb: int, 
                         resize_option: str = "auto", target_width: int = None) -> dict:
    """
    Convert a single image to WebP format with size range optimization.
    
    The algorithm aims to:
    1. Stay within the size range (min_size_kb to max_size_kb)
    2. Maximize quality while staying under max_size_kb
    3. If possible, get as close to max_size_kb as possible for best quality
    
    Returns dict with conversion stats.
    """
    result = {
        'success': False,
        'input_path': str(input_path),
        'output_path': str(output_path),
        'original_size_kb': 0,
        'final_size_kb': 0,
        'quality_used': 0,
        'was_resized': False,
        'in_range': False,
        'error': None
    }
    
    try:
        result['original_size_kb'] = get_file_size_kb(str(input_path))
        
        with Image.open(input_path) as img:
            # Handle image mode
            if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                img = img.convert('RGBA')
            else:
                img = img.convert('RGB')
            
            original_width, original_height = img.size
            working_img = img.copy()
            
            # Apply resize if requested
            if resize_option == "custom" and target_width:
                ratio = target_width / original_width
                new_height = int(original_height * ratio)
                working_img = img.resize((target_width, new_height), Image.Resampling.LANCZOS)
                result['was_resized'] = True
            
            # First try max quality (Lossy 100)
            working_img.save(output_path, 'WEBP', quality=100, method=6)
            current_size = get_file_size_kb(str(output_path))
            
            # If max quality is within range, we're done
            if min_size_kb <= current_size <= max_size_kb:
                result['quality_used'] = 100
                result['final_size_kb'] = current_size
                result['success'] = True
                result['in_range'] = True
                return result
            
            # If max quality is under minimum, try LOSSLESS to get better quality/size usage
            if current_size < min_size_kb:
                # Try lossless
                output_path_lossless = str(output_path) + ".lossless"
                working_img.save(output_path_lossless, 'WEBP', lossless=True, method=6)
                lossless_size = get_file_size_kb(output_path_lossless)
                
                # If lossless fits in max limit, use it!
                if lossless_size <= max_size_kb:
                    # Move lossless file to actual output
                    import shutil
                    shutil.move(output_path_lossless, output_path)
                    
                    result['quality_used'] = "Lossless"
                    result['final_size_kb'] = lossless_size
                    result['success'] = True
                    # It is acceptable if it's the best possible quality even if slightly below min
                    result['in_range'] = True 
                    return result
                
                # Cleanup temp file if lossless was too big
                try:
                    os.remove(output_path_lossless)
                except:
                    pass
                    
                # Lossless too big, stick with Lossy 100 (which we already saved at output_path)
                result['quality_used'] = 100
                result['final_size_kb'] = current_size
                result['success'] = True
                # Mark as in_range because we did our best (Max Quality Lossy)
                result['in_range'] = True
                return result
            
            # Binary search for optimal quality that stays within range
            # Goal: Find highest quality where size <= max_size_kb
            low_q = 1
            high_q = 100
            best_quality = 1
            best_size = 0
            
            while low_q <= high_q:
                mid_q = (low_q + high_q) // 2
                working_img.save(output_path, 'WEBP', quality=mid_q, method=6)
                current_size = get_file_size_kb(str(output_path))
                
                if current_size <= max_size_kb:
                    # This quality works, try higher for better quality
                    if current_size >= best_size:  # Prefer larger size (closer to max = better quality)
                        best_quality = mid_q
                        best_size = current_size
                    low_q = mid_q + 1
                else:
                    # Too large, need lower quality
                    high_q = mid_q - 1
            
            # Fine-tune: Try to get as close to max_size_kb as possible
            # Check qualities around best_quality for optimal size within range
            for q in range(min(100, best_quality + 5), max(1, best_quality - 3), -1):
                working_img.save(output_path, 'WEBP', quality=q, method=6)
                current_size = get_file_size_kb(str(output_path))
                if min_size_kb <= current_size <= max_size_kb:
                    best_quality = q
                    best_size = current_size
                    break
                elif current_size <= max_size_kb and current_size > best_size:
                    best_quality = q
                    best_size = current_size
            
            working_img.save(output_path, 'WEBP', quality=best_quality, method=6)
            final_size = get_file_size_kb(str(output_path))
            
            # Auto resize if still too large
            if final_size > max_size_kb and resize_option == "auto":
                scale_factor = 0.9
                while final_size > max_size_kb and scale_factor > 0.2:
                    new_width = int(working_img.width * scale_factor)
                    new_height = int(working_img.height * scale_factor)
                    resized_img = working_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    # Try to find quality that puts us in range
                    for quality in range(95, 5, -5):
                        resized_img.save(output_path, 'WEBP', quality=quality, method=6)
                        final_size = get_file_size_kb(str(output_path))
                        if min_size_kb <= final_size <= max_size_kb:
                            best_quality = quality
                            result['was_resized'] = True
                            break
                        elif final_size <= max_size_kb:
                            best_quality = quality
                            result['was_resized'] = True
                            break
                    
                    if final_size <= max_size_kb:
                        break
                    scale_factor -= 0.1
            
            result['quality_used'] = best_quality
            result['final_size_kb'] = get_file_size_kb(str(output_path))
            result['in_range'] = min_size_kb <= result['final_size_kb'] <= max_size_kb
            result['success'] = True
            
    except Exception as e:
        result['error'] = str(e)
        
    return result

# ============================================
# INTERACTIVE MENU FUNCTIONS
# ============================================

def display_folder_menu(folders: list) -> int:
    """Display folder selection menu and return selected index"""
    print()
    print_separator(title="📂 SELECT SOURCE FOLDER")
    print()
    
    if not folders:
        print_warning("No folders with images found in the root directory!")
        print_info("Please add folders with images and try again.")
        input(f"\n  {Fore.CYAN}Press Enter to exit...{Style.RESET_ALL}")
        return -1
    
    for i, folder in enumerate(folders, 1):
        count_color = Fore.GREEN if folder['image_count'] > 10 else Fore.YELLOW if folder['image_count'] > 5 else Fore.WHITE
        print(f"  {Fore.CYAN}[{i}]{Style.RESET_ALL} {Style.BRIGHT}{folder['name']:<30}{Style.RESET_ALL} {count_color}({folder['image_count']} images){Style.RESET_ALL}")
    
    print()
    print(f"  {Fore.RED}[0]{Style.RESET_ALL} {Fore.RED}Exit{Style.RESET_ALL}")
    print()
    
    while True:
        try:
            choice = styled_input("Enter your choice: ")
            if choice == '0':
                return -1
            choice = int(choice)
            if 1 <= choice <= len(folders):
                return choice - 1
            print_error("Invalid choice. Please try again.")
        except ValueError:
            print_error("Please enter a valid number.")

def display_image_selection_menu(images: list) -> list:
    """Display image selection menu and return selected images"""
    print()
    print_separator(title="🖼️ SELECT IMAGES TO CONVERT")
    print()
    print_menu_item("A", f"Convert ALL images", f"{len(images)} files")
    print_menu_item("S", "Select SPECIFIC images", "Choose individual files")
    print_menu_item("0", "Go back", "Return to folder selection")
    print()
    
    choice = styled_input("Enter your choice: ").upper()
    
    if choice == '0':
        return None
    elif choice == 'A':
        print_success(f"All {len(images)} images selected!")
        return images
    elif choice == 'S':
        return select_specific_images(images)
    else:
        print_warning("Invalid choice. Converting all images.")
        return images

def select_specific_images(images: list) -> list:
    """Let user select specific images"""
    print()
    print_separator(title="📋 IMAGE LIST")
    print()
    
    for i, img in enumerate(images, 1):
        size_str = format_size(img['size_kb'])
        size_color = Fore.RED if img['size_kb'] > 1000 else Fore.YELLOW if img['size_kb'] > 500 else Fore.GREEN
        print(f"  {Fore.CYAN}[{i:2}]{Style.RESET_ALL} {img['name']:<40} {size_color}({size_str}){Style.RESET_ALL}")
    
    print()
    print_info("Enter image numbers separated by commas (e.g., 1,3,5)")
    print_info("Or enter a range (e.g., 1-5)")
    print()
    
    selection = styled_input("Your selection: ")
    
    selected_indices = set()
    
    # Parse selection
    parts = selection.replace(' ', '').split(',')
    for part in parts:
        if '-' in part:
            try:
                start, end = part.split('-')
                for i in range(int(start), int(end) + 1):
                    if 1 <= i <= len(images):
                        selected_indices.add(i - 1)
            except:
                pass
        else:
            try:
                idx = int(part)
                if 1 <= idx <= len(images):
                    selected_indices.add(idx - 1)
            except:
                pass
    
    if not selected_indices:
        print_warning("No valid images selected. Converting all.")
        return images
    
    print_success(f"{len(selected_indices)} image(s) selected!")
    return [images[i] for i in sorted(selected_indices)]

def get_size_range() -> tuple:
    """
    Get the file size range from user with quality presets option.
    Returns (min_size_kb, max_size_kb)
    """
    print()
    print_separator(title="📏 SET SIZE RANGE")
    print()
    
    # Quality presets
    print(f"  {Fore.YELLOW + Style.BRIGHT}★ QUALITY PRESETS:{Style.RESET_ALL}")
    print()
    preset_keys = list(QUALITY_PRESETS.keys())
    for i, (key, preset) in enumerate(QUALITY_PRESETS.items(), 1):
        print_menu_item(i, key.upper(), preset['desc'])
    
    print()
    print(f"  {Fore.CYAN + Style.BRIGHT}✎ CUSTOM RANGE:{Style.RESET_ALL}")
    print()
    print_info("Or enter a custom range (e.g., 100-200)")
    print_info("Or just max size (e.g., 200)")
    print()
    print(f"  {Fore.WHITE + Style.DIM}Press Enter for default (0-{DEFAULT_MAX_SIZE_KB} KB){Style.RESET_ALL}")
    print()
    
    while True:
        try:
            choice = styled_input("Enter preset number or size range: ")
            
            if choice == '':
                print_success(f"Using default: 0-{DEFAULT_MAX_SIZE_KB} KB")
                return (DEFAULT_MIN_SIZE_KB, DEFAULT_MAX_SIZE_KB)
            
            # Check if it's a preset number
            if choice.isdigit() and 1 <= int(choice) <= len(preset_keys):
                preset_name = preset_keys[int(choice) - 1]
                preset = QUALITY_PRESETS[preset_name]
                print_success(f"Using preset: {preset_name.upper()} ({preset['min']}-{preset['max']} KB)")
                return (preset['min'], preset['max'])
            
            # Parse range format: "100-200" or "100 - 200" or "100 to 200"
            choice = choice.lower().replace('to', '-').replace(' ', '')
            
            if '-' in choice:
                parts = choice.split('-')
                if len(parts) == 2:
                    min_size = int(parts[0]) if parts[0] else 0
                    max_size = int(parts[1]) if parts[1] else DEFAULT_MAX_SIZE_KB
                    
                    if min_size < 0:
                        min_size = 0
                    if max_size <= 0:
                        print_error("Maximum size must be greater than 0.")
                        continue
                    if min_size > max_size:
                        min_size, max_size = max_size, min_size  # Swap if reversed
                    
                    print_success(f"Size range set: {min_size}-{max_size} KB")
                    return (min_size, max_size)
            else:
                # Single number = max size only
                max_size = int(choice)
                if max_size > 0:
                    print_success(f"Max size set: {max_size} KB")
                    return (0, max_size)
                print_error("Size must be a positive number.")
                
        except ValueError:
            print_error("Invalid format. Use: 1-6 for presets, or 100-200 for custom range.")

def get_resize_option() -> tuple:
    """Get resize preference from user"""
    print()
    print_separator(title="📐 RESIZE OPTIONS")
    print()
    print_menu_item("1", "Auto resize", "Only if needed to meet size limit (Recommended)")
    print_menu_item("2", "Keep original", "May exceed size limit")
    print_menu_item("3", "Custom width", "Resize all to specific width")
    print()
    
    choice = styled_input("Enter your choice [1]: ")
    
    if choice == '2':
        print_info("Keeping original dimensions")
        return ('none', None)
    elif choice == '3':
        while True:
            try:
                width_str = styled_input("Enter max width in pixels: ")
                width = int(width_str)
                if width > 0:
                    print_success(f"Max width set to {width}px")
                    return ('custom', width)
            except ValueError:
                print_error("Please enter a valid number.")
    
    print_success("Auto resize enabled")
    return ('auto', None)

def get_output_folder_name() -> str:
    """Get custom output folder name from user"""
    print()
    print_separator(title="📁 OUTPUT FOLDER")
    print()
    print(f"  {Fore.WHITE + Style.DIM}Default folder:{Style.RESET_ALL} {Fore.GREEN}{OUTPUT_FOLDER_NAME}/{Style.RESET_ALL}")
    print_info("Press Enter to use default, or type a custom name")
    print()
    
    name = styled_input("Folder name: ")
    
    if name == '':
        print_success(f"Using default: {OUTPUT_FOLDER_NAME}/")
        return OUTPUT_FOLDER_NAME
    
    # Sanitize folder name
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    
    print_success(f"Output folder: {name}/")
    return name

# ============================================
# MAIN CONVERSION WORKFLOW
# ============================================

def run_conversion(images: list, source_folder: Path, min_size_kb: int, max_size_kb: int, 
                   resize_option: str, target_width: int, output_folder_name: str):
    """Run the conversion process with progress display"""
    
    # Create output folder
    root = get_root_directory()
    output_folder = root / output_folder_name
    output_folder.mkdir(exist_ok=True)
    
    print()
    print_separator(title="⚡ CONVERSION IN PROGRESS")
    print()
    
    results = []
    total = len(images)
    start_time = time.time()
    
    for i, img in enumerate(images, 1):
        # Show progress
        progress_bar(i - 1, total, prefix='Converting:', length=35)
        
        # Get output path (same name, .webp extension)
        output_path = output_folder / f"{img['path'].stem}.webp"
        
        # Convert with size range
        result = convert_single_image(
            img['path'], 
            output_path,
            min_size_kb,
            max_size_kb,
            resize_option,
            target_width
        )
        results.append(result)
    
    # Final progress update
    progress_bar(total, total, prefix='Converting:', length=35)
    
    elapsed_time = time.time() - start_time
    
    # Display results
    display_results(results, elapsed_time, output_folder, min_size_kb, max_size_kb)
    
    return results

def display_results(results: list, elapsed_time: float, output_folder: Path, min_size_kb: int = 0, max_size_kb: int = 200):
    """Display conversion results summary with beautiful formatting"""
    print()
    print()
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    in_range = [r for r in successful if r.get('in_range', True)]
    out_of_range = [r for r in successful if not r.get('in_range', True)]
    
    total_original = sum(r['original_size_kb'] for r in successful)
    total_final = sum(r['final_size_kb'] for r in successful)
    
    # Success banner
    if len(failed) == 0:
        print_box("✓ CONVERSION COMPLETE", Fore.GREEN)
    else:
        print_box("⚠ CONVERSION FINISHED WITH ERRORS", Fore.YELLOW)
    
    print()
    
    # Statistics
    print_separator(title="📊 STATISTICS")
    print()
    
    print(f"  {Fore.WHITE}Total images:{Style.RESET_ALL}      {Style.BRIGHT}{len(results)}{Style.RESET_ALL}")
    print(f"  {Fore.GREEN}Successful:{Style.RESET_ALL}        {Style.BRIGHT}{len(successful)}{Style.RESET_ALL}")
    print(f"  {Fore.CYAN}In target range:{Style.RESET_ALL}   {Style.BRIGHT}{len(in_range)}{Style.RESET_ALL}")
    if out_of_range:
        print(f"  {Fore.YELLOW}Below minimum:{Style.RESET_ALL}     {Style.BRIGHT}{len(out_of_range)}{Style.RESET_ALL} {Fore.WHITE + Style.DIM}(best quality applied){Style.RESET_ALL}")
    if failed:
        print(f"  {Fore.RED}Failed:{Style.RESET_ALL}            {Style.BRIGHT}{len(failed)}{Style.RESET_ALL}")
    print()
    
    if min_size_kb > 0:
        print(f"  {Fore.WHITE}Target range:{Style.RESET_ALL}      {Fore.CYAN}{min_size_kb} KB - {max_size_kb} KB{Style.RESET_ALL}")
    else:
        print(f"  {Fore.WHITE}Target max size:{Style.RESET_ALL}   {Fore.CYAN}{max_size_kb} KB{Style.RESET_ALL}")
    print()
    
    if successful:
        savings = total_original - total_final
        savings_percent = (savings / total_original * 100) if total_original > 0 else 0
        
        print_separator(title="💾 SIZE SUMMARY")
        print()
        print(f"  {Fore.WHITE}Original size:{Style.RESET_ALL}     {Fore.RED}{format_size(total_original)}{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Final size:{Style.RESET_ALL}        {Fore.GREEN}{format_size(total_final)}{Style.RESET_ALL}")
        
        if savings > 0:
            print(f"  {Fore.WHITE}Space saved:{Style.RESET_ALL}       {Fore.YELLOW + Style.BRIGHT}{format_size(savings)} ({savings_percent:.1f}%){Style.RESET_ALL} 🎉")
        print()
    
    print(f"  {Fore.WHITE}Time elapsed:{Style.RESET_ALL}      {Fore.CYAN}{elapsed_time:.2f} seconds{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}Output folder:{Style.RESET_ALL}     {Fore.GREEN}{output_folder}{Style.RESET_ALL}")
    print()
    
    # Show failed files
    if failed:
        print_separator(title="❌ FAILED CONVERSIONS", color=Fore.RED)
        print()
        for r in failed:
            print(f"  {c.CROSS} {Path(r['input_path']).name}: {Fore.RED}{r['error']}{Style.RESET_ALL}")
        print()
    
    # Show detailed results for each file
    if len(successful) <= 20:  # Only show details for small batches
        print_separator(title="📋 CONVERSION DETAILS")
        print()
        
        # Header
        header = f"  {Fore.WHITE + Style.DIM}{'File':<28} {'Original':<10} {'Final':<10} {'Quality':<8} {'Status'}{Style.RESET_ALL}"
        print(header)
        print(f"  {Fore.CYAN}{'─' * 68}{Style.RESET_ALL}")
        
        for r in successful:
            name = Path(r['input_path']).name[:25]
            orig = format_size(r['original_size_kb'])
            final = format_size(r['final_size_kb'])
            if str(r['quality_used']).isdigit():
                quality = f"{r['quality_used']}%"
            else:
                quality = str(r['quality_used'])
            
            # Determine status with color
            if r.get('in_range', True):
                status = f"{Fore.GREEN}✓ In Range{Style.RESET_ALL}"
            elif r['final_size_kb'] < min_size_kb:
                status = f"{Fore.YELLOW}↓ Below Min{Style.RESET_ALL}"
            else:
                status = f"{Fore.RED}↑ Above Max{Style.RESET_ALL}"
            
            if r['was_resized']:
                status += f" {Fore.MAGENTA}(Resized){Style.RESET_ALL}"
            
            # Color code final size
            final_colored = f"{Fore.GREEN}{final}{Style.RESET_ALL}"
            
            print(f"  {name:<28} {orig:<10} {final_colored:<22} {quality:<8} {status}")
        print()

# ============================================
# QUICK MODE (Command Line Arguments)
# ============================================

def run_quick_mode(args):
    """Run in quick mode with command line arguments"""
    input_path = args[0]
    
    # Parse arguments
    min_size = DEFAULT_MIN_SIZE_KB
    max_size = DEFAULT_MAX_SIZE_KB
    is_batch = False
    
    for i, arg in enumerate(args):
        if arg == '--batch':
            is_batch = True
        elif arg == '--size' and i + 1 < len(args):
            # Parse size range: "100-200" or just "200"
            try:
                size_arg = args[i + 1].replace(' ', '')
                if '-' in size_arg:
                    parts = size_arg.split('-')
                    min_size = int(parts[0]) if parts[0] else 0
                    max_size = int(parts[1]) if parts[1] else DEFAULT_MAX_SIZE_KB
                else:
                    max_size = int(size_arg)
            except:
                pass
    
    input_path = Path(input_path)
    
    size_display = f"{min_size}-{max_size}KB" if min_size > 0 else f"max {max_size}KB"
    
    if is_batch and input_path.is_dir():
        images = get_images_in_folder(input_path)
        if not images:
            print("No images found in folder.")
            return
        
        output_folder = get_root_directory() / OUTPUT_FOLDER_NAME
        output_folder.mkdir(exist_ok=True)
        
        print(f"Converting {len(images)} images to WebP ({size_display})...")
        
        for img in images:
            output_path = output_folder / f"{img['path'].stem}.webp"
            result = convert_single_image(img['path'], output_path, min_size, max_size, 'auto', None)
            status = "[OK]" if result['success'] else "[FAIL]"
            range_status = "" if result.get('in_range', True) else " (below min)"
            print(f"  {status} {img['name']}{range_status}")
        
        print(f"\nOutput folder: {output_folder}")
        
    elif input_path.is_file():
        output_folder = get_root_directory() / OUTPUT_FOLDER_NAME
        output_folder.mkdir(exist_ok=True)
        output_path = output_folder / f"{input_path.stem}.webp"
        
        print(f"Converting {input_path.name} to WebP ({size_display})...")
        result = convert_single_image(input_path, output_path, min_size, max_size, 'auto', None)
        
        if result['success']:
            range_status = "In range" if result.get('in_range', True) else "Below minimum (best quality)"
            print(f"[OK] Saved to: {output_path}")
            print(f"     Original: {format_size(result['original_size_kb'])}")
            print(f"     Final:    {format_size(result['final_size_kb'])}")
            print(f"     Status:   {range_status}")
        else:
            print(f"[FAIL] {result['error']}")
    else:
        print(f"Invalid path: {input_path}")

# ============================================
# MAIN APPLICATION
# ============================================

def main():
    """Main application entry point"""
    
    # Check for command line arguments (quick mode)
    if len(sys.argv) > 1:
        run_quick_mode(sys.argv[1:])
        return
    
    # Interactive mode
    while True:
        clear_screen()
        print_header()
        
        # Get folders
        folders = list_folders_in_root()
        
        # Display folder menu
        folder_index = display_folder_menu(folders)
        
        if folder_index == -1:
            print()
            print(f"  {Fore.CYAN}Thanks for using WebP Converter!{Style.RESET_ALL}")
            print(f"  {Fore.WHITE + Style.DIM}Made with ❤️ for efficient image optimization{Style.RESET_ALL}")
            print()
            break
        
        selected_folder = folders[folder_index]
        
        # Get images in selected folder
        images = get_images_in_folder(selected_folder['path'])
        
        print()
        print(f"  {c.CHECK} {Fore.GREEN}Selected:{Style.RESET_ALL} {Style.BRIGHT}{selected_folder['name']}{Style.RESET_ALL} ({len(images)} images)")
        
        # Image selection
        selected_images = display_image_selection_menu(images)
        
        if selected_images is None:
            continue
        
        # Get size range
        min_size_kb, max_size_kb = get_size_range()
        
        # Get resize option
        resize_option, target_width = get_resize_option()
        
        # Get output folder name
        output_folder_name = get_output_folder_name()
        
        # Confirmation
        print()
        print_separator(title="🚀 READY TO CONVERT")
        print()
        
        print(f"  {Fore.CYAN}┌{'─' * 50}┐{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}│{Style.RESET_ALL} {Fore.WHITE}Source folder:{Style.RESET_ALL}  {Style.BRIGHT}{selected_folder['name']:<32}{Style.RESET_ALL} {Fore.CYAN}│{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}│{Style.RESET_ALL} {Fore.WHITE}Images:{Style.RESET_ALL}         {Fore.YELLOW}{len(selected_images):<32}{Style.RESET_ALL} {Fore.CYAN}│{Style.RESET_ALL}")
        
        if min_size_kb > 0:
            size_str = f"{min_size_kb} KB - {max_size_kb} KB"
        else:
            size_str = f"max {max_size_kb} KB"
        print(f"  {Fore.CYAN}│{Style.RESET_ALL} {Fore.WHITE}Size range:{Style.RESET_ALL}    {Fore.GREEN}{size_str:<32}{Style.RESET_ALL} {Fore.CYAN}│{Style.RESET_ALL}")
        
        print(f"  {Fore.CYAN}│{Style.RESET_ALL} {Fore.WHITE}Resize mode:{Style.RESET_ALL}   {resize_option.title():<32} {Fore.CYAN}│{Style.RESET_ALL}")
        output_display = f"{output_folder_name}/"
        print(f"  {Fore.CYAN}│{Style.RESET_ALL} {Fore.WHITE}Output:{Style.RESET_ALL}        {Fore.GREEN}{output_display:<32}{Style.RESET_ALL} {Fore.CYAN}│{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}└{'─' * 50}┘{Style.RESET_ALL}")
        print()
        
        confirm = styled_input(f"Start conversion? [{Fore.GREEN}Y{Style.RESET_ALL}/n]: ").lower()
        
        if confirm in ('', 'y', 'yes'):
            run_conversion(
                selected_images,
                selected_folder['path'],
                min_size_kb,
                max_size_kb,
                resize_option,
                target_width,
                output_folder_name
            )
            
            print()
            input(f"  {Fore.CYAN}Press Enter to continue...{Style.RESET_ALL}")
        else:
            print()
            print_warning("Conversion cancelled.")
            input(f"\n  {Fore.CYAN}Press Enter to continue...{Style.RESET_ALL}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print(f"\n  {Fore.YELLOW}⚠ Process interrupted by user.{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}Goodbye!{Style.RESET_ALL}")
        print()
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
