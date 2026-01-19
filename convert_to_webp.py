"""
🖼️ Advanced Image to WebP Converter
Interactive CLI tool with folder selection, batch processing, and more!
"""

import os
import sys
import time
from pathlib import Path
from datetime import datetime

# Auto-install dependencies
def install_dependencies():
    required = ['Pillow']
    import subprocess
    for package in required:
        try:
            __import__(package.lower() if package != 'Pillow' else 'PIL')
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])

install_dependencies()

from PIL import Image

# ============================================
# CONFIGURATION
# ============================================
SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.tif', '.ico', '.webp', '.heic', '.heif'}
DEFAULT_MIN_SIZE_KB = 0
DEFAULT_MAX_SIZE_KB = 200
OUTPUT_FOLDER_NAME = "webp_converted"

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

def print_header():
    """Print the application header"""
    width = min(get_terminal_width(), 70)
    print("\n" + "=" * width)
    print(" " * ((width - 40) // 2) + "IMAGE TO WEBP CONVERTER")
    print(" " * ((width - 50) // 2) + "Fast, Efficient, Size-Optimized Conversion")
    print("=" * width + "\n")

def print_separator(char="-", title=""):
    """Print a separator line"""
    width = min(get_terminal_width(), 70)
    if title:
        side = (width - len(title) - 2) // 2
        print(char * side + f" {title} " + char * side)
    else:
        print(char * width)

def progress_bar(current, total, prefix='Progress:', suffix='Complete', length=40):
    """Display a progress bar"""
    percent = ("{0:.1f}").format(100 * (current / float(total)))
    filled = int(length * current // total)
    bar = '#' * filled + '-' * (length - filled)
    print(f'\r{prefix} [{bar}] {percent}% {suffix}', end='\r')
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
            
            # First try max quality
            working_img.save(output_path, 'WEBP', quality=100, method=6)
            current_size = get_file_size_kb(str(output_path))
            
            # If max quality is within range, we're done
            if min_size_kb <= current_size <= max_size_kb:
                result['quality_used'] = 100
                result['final_size_kb'] = current_size
                result['success'] = True
                result['in_range'] = True
                return result
            
            # If max quality is under minimum, keep it (best we can do)
            if current_size < min_size_kb:
                result['quality_used'] = 100
                result['final_size_kb'] = current_size
                result['success'] = True
                result['in_range'] = False  # Below minimum, but best quality possible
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
    print_separator(title="SELECT SOURCE FOLDER")
    print()
    
    if not folders:
        print("  No folders with images found in the root directory!")
        print("  Please add folders with images and try again.")
        return -1
    
    for i, folder in enumerate(folders, 1):
        print(f"  [{i}] {folder['name']:<30} ({folder['image_count']} images)")
    
    print()
    print(f"  [0] Exit")
    print()
    
    while True:
        try:
            choice = input("  Enter your choice: ").strip()
            if choice == '0':
                return -1
            choice = int(choice)
            if 1 <= choice <= len(folders):
                return choice - 1
            print("  Invalid choice. Please try again.")
        except ValueError:
            print("  Please enter a valid number.")

def display_image_selection_menu(images: list) -> list:
    """Display image selection menu and return selected images"""
    print()
    print_separator(title="SELECT IMAGES TO CONVERT")
    print()
    print(f"  [A] Convert ALL images ({len(images)} files)")
    print(f"  [S] Select SPECIFIC images")
    print(f"  [0] Go back")
    print()
    
    choice = input("  Enter your choice: ").strip().upper()
    
    if choice == '0':
        return None
    elif choice == 'A':
        return images
    elif choice == 'S':
        return select_specific_images(images)
    else:
        print("  Invalid choice. Converting all images.")
        return images

def select_specific_images(images: list) -> list:
    """Let user select specific images"""
    print()
    print_separator(title="IMAGE LIST")
    print()
    
    for i, img in enumerate(images, 1):
        size_str = format_size(img['size_kb'])
        print(f"  [{i:2}] {img['name']:<40} ({size_str})")
    
    print()
    print("  Enter image numbers separated by commas (e.g., 1,3,5)")
    print("  Or enter a range (e.g., 1-5)")
    print()
    
    selection = input("  Your selection: ").strip()
    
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
        print("  No valid images selected. Converting all.")
        return images
    
    return [images[i] for i in sorted(selected_indices)]

def get_size_range() -> tuple:
    """
    Get the file size range from user.
    Returns (min_size_kb, max_size_kb)
    """
    print()
    print_separator(title="SET SIZE RANGE")
    print()
    print("  Enter the target size range for output files.")
    print("  The converter will optimize quality to stay within this range.")
    print()
    print("  Examples:")
    print("    100-200  -> Files between 100KB and 200KB")
    print("    0-150    -> Files up to 150KB (no minimum)")
    print("    50-500   -> Files between 50KB and 500KB")
    print()
    print(f"  Press Enter for default (0-{DEFAULT_MAX_SIZE_KB} KB)")
    print()
    
    while True:
        try:
            choice = input("  Size range (min-max KB): ").strip()
            
            if choice == '':
                return (DEFAULT_MIN_SIZE_KB, DEFAULT_MAX_SIZE_KB)
            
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
                        print("  Maximum size must be greater than 0.")
                        continue
                    if min_size > max_size:
                        min_size, max_size = max_size, min_size  # Swap if reversed
                    
                    return (min_size, max_size)
            else:
                # Single number = max size only
                max_size = int(choice)
                if max_size > 0:
                    return (0, max_size)
                print("  Size must be a positive number.")
                
        except ValueError:
            print("  Invalid format. Use: 100-200 or just 200 for max only.")

def get_resize_option() -> tuple:
    """Get resize preference from user"""
    print()
    print_separator(title="RESIZE OPTIONS")
    print()
    print("  [1] Auto resize (only if needed to meet size limit)")
    print("  [2] Keep original dimensions (may exceed size limit)")
    print("  [3] Custom max width")
    print()
    
    choice = input("  Enter your choice [1]: ").strip()
    
    if choice == '2':
        return ('none', None)
    elif choice == '3':
        while True:
            try:
                width = int(input("  Enter max width in pixels: ").strip())
                if width > 0:
                    return ('custom', width)
            except ValueError:
                print("  Please enter a valid number.")
    
    return ('auto', None)

def get_output_folder_name() -> str:
    """Get custom output folder name from user"""
    print()
    print_separator(title="OUTPUT FOLDER")
    print()
    print(f"  Default folder: {OUTPUT_FOLDER_NAME}")
    print("  Press Enter to use default, or type a custom name")
    print()
    
    name = input("  Folder name: ").strip()
    
    if name == '':
        return OUTPUT_FOLDER_NAME
    
    # Sanitize folder name
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    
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
    print_separator(title="CONVERSION IN PROGRESS")
    print()
    
    results = []
    total = len(images)
    start_time = time.time()
    
    for i, img in enumerate(images, 1):
        # Show progress
        progress_bar(i - 1, total, prefix='  Converting:', length=30)
        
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
    progress_bar(total, total, prefix='  Converting:', length=30)
    
    elapsed_time = time.time() - start_time
    
    # Display results
    display_results(results, elapsed_time, output_folder, min_size_kb, max_size_kb)
    
    return results

def display_results(results: list, elapsed_time: float, output_folder: Path, min_size_kb: int = 0, max_size_kb: int = 200):
    """Display conversion results summary"""
    print()
    print_separator(title="CONVERSION COMPLETE")
    print()
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    in_range = [r for r in successful if r.get('in_range', True)]
    out_of_range = [r for r in successful if not r.get('in_range', True)]
    
    total_original = sum(r['original_size_kb'] for r in successful)
    total_final = sum(r['final_size_kb'] for r in successful)
    
    print(f"  Total images:      {len(results)}")
    print(f"  Successful:        {len(successful)}")
    print(f"  In target range:   {len(in_range)}")
    if out_of_range:
        print(f"  Below minimum:     {len(out_of_range)} (best quality applied)")
    print(f"  Failed:            {len(failed)}")
    print()
    
    if min_size_kb > 0:
        print(f"  Target range:      {min_size_kb} KB - {max_size_kb} KB")
    else:
        print(f"  Target max size:   {max_size_kb} KB")
    print()
    
    if successful:
        savings = total_original - total_final
        savings_percent = (savings / total_original * 100) if total_original > 0 else 0
        
        print(f"  Original size:     {format_size(total_original)}")
        print(f"  Final size:        {format_size(total_final)}")
        print(f"  Space saved:       {format_size(savings)} ({savings_percent:.1f}%)")
        print()
    
    print(f"  Time elapsed:      {elapsed_time:.2f} seconds")
    print(f"  Output folder:     {output_folder}")
    print()
    
    # Show failed files
    if failed:
        print_separator(title="FAILED CONVERSIONS")
        print()
        for r in failed:
            print(f"  - {Path(r['input_path']).name}: {r['error']}")
        print()
    
    # Show detailed results for each file
    if len(successful) <= 20:  # Only show details for small batches
        print_separator(title="CONVERSION DETAILS")
        print()
        print(f"  {'File':<30} {'Original':<10} {'Final':<10} {'Quality':<8} {'Status'}")
        print("  " + "-" * 70)
        for r in successful:
            name = Path(r['input_path']).name[:27]
            orig = format_size(r['original_size_kb'])
            final = format_size(r['final_size_kb'])
            quality = f"{r['quality_used']}%"
            
            # Determine status
            if r.get('in_range', True):
                status = "In Range"
            elif r['final_size_kb'] < min_size_kb:
                status = "Below Min"
            else:
                status = "Above Max"
            
            if r['was_resized']:
                status += " (Resized)"
                
            print(f"  {name:<30} {orig:<10} {final:<10} {quality:<8} {status}")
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
            print("\n  Goodbye!\n")
            break
        
        selected_folder = folders[folder_index]
        
        # Get images in selected folder
        images = get_images_in_folder(selected_folder['path'])
        
        print()
        print(f"  Selected: {selected_folder['name']} ({len(images)} images)")
        
        # Image selection
        selected_images = display_image_selection_menu(images)
        
        if selected_images is None:
            continue
        
        print(f"\n  {len(selected_images)} image(s) selected for conversion")
        
        # Get size range
        min_size_kb, max_size_kb = get_size_range()
        if min_size_kb > 0:
            print(f"\n  Size range set to: {min_size_kb} KB - {max_size_kb} KB")
        else:
            print(f"\n  Max size set to: {max_size_kb} KB")
        
        # Get resize option
        resize_option, target_width = get_resize_option()
        
        # Get output folder name
        output_folder_name = get_output_folder_name()
        
        # Confirmation
        print()
        print_separator(title="READY TO CONVERT")
        print()
        print(f"  Source:      {selected_folder['name']}")
        print(f"  Images:      {len(selected_images)}")
        if min_size_kb > 0:
            print(f"  Size range:  {min_size_kb} KB - {max_size_kb} KB")
        else:
            print(f"  Max size:    {max_size_kb} KB")
        print(f"  Resize:      {resize_option.title()}")
        print(f"  Output:      {output_folder_name}/")
        print()
        
        confirm = input("  Start conversion? [Y/n]: ").strip().lower()
        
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
            
            input("\n  Press Enter to continue...")
        else:
            print("\n  Conversion cancelled.")
            input("\n  Press Enter to continue...")


if __name__ == "__main__":
    main()
