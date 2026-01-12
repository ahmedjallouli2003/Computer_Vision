"""
Utility functions for MSI Label Extractor
"""
import cv2
import numpy as np
import os


def load_image(path: str) -> np.ndarray:
    """Load an image from path"""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Image not found: {path}")
    
    image = cv2.imread(path)
    if image is None:
        raise ValueError(f"Could not read image: {path}")
    
    return image


def save_image(image: np.ndarray, path: str) -> None:
    """Save an image to path"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, image)
    print(f"Saved: {path}")


def order_points(pts: np.ndarray) -> np.ndarray:
    """Order 4 points: top-left, top-right, bottom-right, bottom-left"""
    rect = np.zeros((4, 2), dtype="float32")
    
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]  # top-left
    rect[2] = pts[np.argmax(s)]  # bottom-right
    
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]  # top-right
    rect[3] = pts[np.argmax(diff)]  # bottom-left
    
    return rect
