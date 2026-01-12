"""
Configuration settings for MSI Label Extractor
"""
import os

# Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
DEBUG_DIR = os.path.join(BASE_DIR, "debug")

# Create directories if they don't exist
for directory in [INPUT_DIR, OUTPUT_DIR, DEBUG_DIR]:
    os.makedirs(directory, exist_ok=True)

# Alignment settings
TARGET_WIDTH = 480
TARGET_HEIGHT = 740

# OCR settings
TESSERACT_CONFIG = "--oem 3 --psm 6"

# HSV thresholds for white label detection
HSV_LOWER_WHITE = (0, 0, 180)
HSV_UPPER_WHITE = (180, 60, 255)
GRAY_THRESHOLD = 170

# Label detection constraints
MIN_LABEL_AREA_RATIO = 0.05  # 5% of image
MAX_LABEL_AREA_RATIO = 0.70  # 70% of image
MIN_ASPECT_RATIO = 1.2
MAX_ASPECT_RATIO = 3.0
