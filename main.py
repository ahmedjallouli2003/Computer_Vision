"""
MSI Label Extractor - Main Entry Point

Usage:
    python main.py <image_path>
    python main.py input/scanned-form55.jpg
    
Output:
    - output/aligned_label.jpg
    - output/extracted_specs.json
"""
import sys
import os
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import INPUT_DIR, OUTPUT_DIR, DEBUG_DIR
from src.utils import load_image, save_image
from src.alignment import align_label
from src.extraction import extract_specs, generate_description


def process_image(image_path: str) -> dict:
    """
    Process a single image through the full pipeline
    
    Args:
        image_path: Path to input image
        
    Returns:
        Dictionary with specs and description
    """
    print("="*60)
    print("MSI LABEL EXTRACTOR")
    print("="*60)
    
    # Resolve path
    if not os.path.isabs(image_path):
        # Try relative to current dir, then input dir
        if os.path.exists(image_path):
            full_path = image_path
        else:
            full_path = os.path.join(INPUT_DIR, image_path)
    else:
        full_path = image_path
    
    print(f"\nInput: {full_path}")
    
    # Step 1: Load image
    print("\n[STEP 1] Loading image...")
    image = load_image(full_path)
    print(f"Image size: {image.shape}")
    
    # Step 2: Align label
    print("\n[STEP 2] Aligning label...")
    aligned = align_label(image, save_debug=True)
    
    aligned_path = os.path.join(OUTPUT_DIR, "aligned_label.jpg")
    save_image(aligned, aligned_path)
    
    # Step 3: Extract specs
    print("\n[STEP 3] Extracting specs...")
    specs = extract_specs(aligned)
    
    # Step 4: Generate description
    print("\n[STEP 4] Generating description...")
    description = generate_description(specs)
    
    # Prepare output
    output_data = {
        "source_image": os.path.basename(full_path),
        "specs": specs,
        "description": description
    }
    
    # Save JSON
    json_path = os.path.join(OUTPUT_DIR, "extracted_specs.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=4, ensure_ascii=False)
    print(f"\nSaved: {json_path}")
    
    # Print results
    print("\n" + "="*60)
    print("EXTRACTED SPECS:")
    print("="*60)
    for key, value in specs.items():
        print(f"  {key}: {value}")
    
    print("\n" + "="*60)
    print("GENERATED DESCRIPTION:")
    print("="*60)
    print(description)
    
    print("\n" + "="*60)
    print("OUTPUT FILES:")
    print("="*60)
    print(f"  - {aligned_path}")
    print(f"  - {json_path}")
    print(f"  - {os.path.join(DEBUG_DIR, 'debug_mask.jpg')}")
    print(f"  - {os.path.join(DEBUG_DIR, 'debug_corners.jpg')}")
    
    return output_data


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("MSI Label Extractor")
        print("-" * 40)
        print("Usage: python main.py <image_path>")
        print()
        print("Examples:")
        print("  python main.py scanned-form55.jpg")
        print("  python main.py input/photo.jpg")
        print("  python main.py C:/path/to/image.jpg")
        print()
        print("Place images in the 'input' folder or provide full path.")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    try:
        process_image(image_path)
        print("\n✓ Pipeline completed successfully!")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
