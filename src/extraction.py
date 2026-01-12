"""
OCR and Field Extraction Module
Extracts specs from aligned label image
"""
import cv2
import numpy as np
import pytesseract
import re
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TESSERACT_CONFIG


def preprocess_for_ocr(image: np.ndarray) -> str:
    """
    Try multiple preprocessing methods and return best OCR result
    
    Args:
        image: BGR image
        
    Returns:
        Best OCR text result
    """
    results = []
    
    # Scale up for better OCR
    scale = 2
    resized = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    
    # Method 1: Otsu threshold
    _, thresh1 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    results.append(pytesseract.image_to_string(thresh1, config=TESSERACT_CONFIG))
    
    # Method 2: Adaptive threshold
    thresh2 = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                     cv2.THRESH_BINARY, 11, 2)
    results.append(pytesseract.image_to_string(thresh2, config=TESSERACT_CONFIG))
    
    # Method 3: CLAHE enhanced
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    results.append(pytesseract.image_to_string(enhanced, config=TESSERACT_CONFIG))
    
    # Method 4: Denoise + threshold
    denoised = cv2.fastNlMeansDenoising(gray, h=10)
    _, thresh4 = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    results.append(pytesseract.image_to_string(thresh4, config=TESSERACT_CONFIG))
    
    # Return longest result
    return max(results, key=len)


def extract_field(pattern: str, text: str) -> str:
    """Extract a field using regex pattern"""
    match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip() if match else "Not specified"


def clean_value(value: str) -> str:
    """Clean OCR artifacts from extracted value"""
    if value == "Not specified":
        return value
    value = re.sub(r'\s*[\|\}\]\[\{\\].*$', '', value)
    value = re.sub(r'[_\|]+$', '', value)
    value = re.sub(r'\s+', ' ', value)
    return value.strip()


def extract_specs(image: np.ndarray) -> dict:
    """
    Extract all specs from aligned label image
    
    Args:
        image: Aligned BGR image
        
    Returns:
        Dictionary of extracted specs
    """
    print("Running OCR...")
    text = preprocess_for_ocr(image)
    
    print("\n" + "="*50)
    print("RAW OCR TEXT:")
    print("="*50)
    print(text)
    print("="*50 + "\n")
    
    # Extract all fields
    specs = {
        "model_name": clean_value(extract_field(r"((?:GF|Thin)\s*\d+\s*\w*\s*\d*\w*)", text)),
        "mkt_name": clean_value(extract_field(r"MKT\s*(?:NAME)?\s*[:\-]?\s*(.+)", text)),
        "product_sku": clean_value(extract_field(r"(?:Product\s*)?SKU\s*[:\-]?\s*(.+)", text)),
        "erp_pn": clean_value(extract_field(r"ERP\s*P/?N\s*[:\-]?\s*(.+)", text)),
        "serial": clean_value(extract_field(r"S/?N\s*[:\-]?\s*([A-Z0-9]+)", text)),
        "ean_code": clean_value(extract_field(r"EAN\s*(?:CODE)?[:\s]*(\d[\d\s]*\d)", text)),
        "color": clean_value(extract_field(r"Colou?r\s*[:\-]?\s*(.+)", text)),
        "display": clean_value(extract_field(r"(?:LED\s*Panel|L[Ee][Dd]\s*Panel)\s*[:\-]?\s*(.+)", text)),
        "cpu": clean_value(extract_field(r"CPU\s*[:\-]?\s*(.+)", text)),
        "gpu": clean_value(extract_field(r"VGA\s*[:\-]?\s*(.+)", text)),
        "storage": clean_value(extract_field(r"HDD\s*[:\-]?\s*(.+)", text)),
        "ram": clean_value(extract_field(r"RAM\s*[:\-]?\s*(.+)", text)),
        "odd": clean_value(extract_field(r"ODD\s*[:\-]?\s*(.+)", text)),
        "wireless": clean_value(extract_field(r"RF\s*[:\-]?\s*(.+)", text)),
        "os": clean_value(extract_field(r"OS\s*[:\-]?\s*(.+)", text)),
        "keyboard": clean_value(extract_field(r"Keyboard\s*[:\-]?\s*(.+)", text)),
        "battery": clean_value(extract_field(r"Battery\s*[:\-]?\s*(.+)", text)),
        "part_no": clean_value(extract_field(r"PART\s*(?:NO)?[:\.\s]*([A-Z0-9\-]+)", text)),
    }
    
    return specs


def generate_description(specs: dict) -> str:
    """
    Generate French product description from specs
    
    Args:
        specs: Dictionary of specs
        
    Returns:
        Formatted description string
    """
    parts = []
    
    field_templates = [
        ("display", "Écran {}"),
        ("cpu", "Processeur: {}"),
        ("os", "Système d'exploitation: {}"),
        ("ram", "Mémoire RAM: {}"),
        ("storage", "Disque dur: {}"),
        ("gpu", "Carte graphique: {}"),
        ("wireless", "Connectivité: {}"),
        ("keyboard", "Clavier: {}"),
        ("color", "Couleur: {}"),
        ("battery", "Batterie: {}"),
    ]
    
    for field, template in field_templates:
        if specs.get(field, "Not specified") != "Not specified":
            parts.append(template.format(specs[field]))
    
    return " - ".join(parts) if parts else "No specs extracted"
