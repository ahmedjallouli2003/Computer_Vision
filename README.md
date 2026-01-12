# MSI Label Extractor

Extract laptop specifications from MSI box label photos.

## Features

- Detects white label on dark MSI box
- Corrects perspective/rotation
- OCR with multiple preprocessing methods
- Extracts all specs (CPU, GPU, RAM, etc.)
- Generates French product description
- Outputs JSON

## Installation

```bash
pip install -r requirements.txt
```

Also install Tesseract OCR:
- Windows: https://github.com/UB-Mannheim/tesseract/wiki
- Add to PATH or set `pytesseract.pytesseract.tesseract_cmd`

## Usage

```bash
# From project directory
python main.py <image_path>

# Examples
python main.py scanned-form55.jpg
python main.py input/my_photo.jpg
python main.py "C:\Photos\msi_box.jpg"
```

## Project Structure

```
msi_extractor/
├── main.py              # Run this
├── config.py            # Settings
├── requirements.txt     # Dependencies
├── README.md            # This file
├── src/                 # Source code
│   ├── alignment.py     # Label detection
│   ├── extraction.py    # OCR & parsing
│   └── utils.py         # Helpers
├── input/               # Put images here
├── output/              # Results saved here
└── debug/               # Debug images
```

## Output

- `output/aligned_label.jpg` - Straightened label
- `output/extracted_specs.json` - Extracted data
- `debug/debug_mask.jpg` - Detection mask
- `debug/debug_corners.jpg` - Detected corners

## Configuration

Edit `config.py` to adjust:
- Target image size
- HSV thresholds for label detection
- Tesseract settings
