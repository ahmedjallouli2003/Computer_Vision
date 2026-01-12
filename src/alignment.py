"""
Label Detection and Alignment Module
Detects MSI label on box and straightens it
"""
import cv2
import numpy as np
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    TARGET_WIDTH, TARGET_HEIGHT, DEBUG_DIR,
    HSV_LOWER_WHITE, HSV_UPPER_WHITE, GRAY_THRESHOLD,
    MIN_LABEL_AREA_RATIO, MAX_LABEL_AREA_RATIO,
    MIN_ASPECT_RATIO, MAX_ASPECT_RATIO
)
from src.utils import order_points, save_image


def find_label_contour(image: np.ndarray) -> np.ndarray:
    """
    Find the white label region on the dark MSI box
    
    Args:
        image: BGR image
        
    Returns:
        4 corner points of the label, or None if not found
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    
    # Method 1: HSV mask for white regions
    lower = np.array(HSV_LOWER_WHITE)
    upper = np.array(HSV_UPPER_WHITE)
    mask_hsv = cv2.inRange(hsv, lower, upper)
    
    # Method 2: Grayscale threshold
    _, mask_gray = cv2.threshold(gray, GRAY_THRESHOLD, 255, cv2.THRESH_BINARY)
    
    # Combine masks
    mask = cv2.bitwise_or(mask_hsv, mask_gray)
    
    # Morphological cleanup
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=3)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
    
    # Save debug mask
    save_image(mask, os.path.join(DEBUG_DIR, "debug_mask.jpg"))
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return None
    
    # Find best rectangular contour
    img_area = image.shape[0] * image.shape[1]
    best_contour = None
    best_score = 0
    
    for cnt in contours:
        area = cv2.contourArea(cnt)
        
        # Check area constraints
        if not (MIN_LABEL_AREA_RATIO * img_area < area < MAX_LABEL_AREA_RATIO * img_area):
            continue
        
        # Check aspect ratio
        x, y, w, h = cv2.boundingRect(cnt)
        aspect = max(w, h) / min(w, h) if min(w, h) > 0 else 0
        
        if not (MIN_ASPECT_RATIO < aspect < MAX_ASPECT_RATIO):
            continue
        
        # Score by area and rectangularity
        rect_area = w * h
        rectangularity = area / rect_area if rect_area > 0 else 0
        score = area * rectangularity
        
        if score > best_score:
            best_score = score
            best_contour = cnt
    
    if best_contour is None:
        return None
    
    # Get minimum area rectangle
    rect = cv2.minAreaRect(best_contour)
    box = cv2.boxPoints(rect)
    box = np.intp(box)
    
    return box


def extract_and_straighten(image: np.ndarray, corners: np.ndarray) -> np.ndarray:
    """
    Extract label region and apply perspective correction
    
    Args:
        image: Original BGR image
        corners: 4 corner points
        
    Returns:
        Straightened label image
    """
    rect = order_points(corners.astype("float32"))
    
    # Determine orientation
    width = np.linalg.norm(rect[1] - rect[0])
    height = np.linalg.norm(rect[3] - rect[0])
    
    if width > height:
        # Landscape - swap and rotate
        dst = np.array([
            [0, 0],
            [TARGET_HEIGHT - 1, 0],
            [TARGET_HEIGHT - 1, TARGET_WIDTH - 1],
            [0, TARGET_WIDTH - 1]
        ], dtype="float32")
        M = cv2.getPerspectiveTransform(rect, dst)
        warped = cv2.warpPerspective(image, M, (TARGET_HEIGHT, TARGET_WIDTH))
        warped = cv2.rotate(warped, cv2.ROTATE_90_COUNTERCLOCKWISE)
    else:
        # Portrait
        dst = np.array([
            [0, 0],
            [TARGET_WIDTH - 1, 0],
            [TARGET_WIDTH - 1, TARGET_HEIGHT - 1],
            [0, TARGET_HEIGHT - 1]
        ], dtype="float32")
        M = cv2.getPerspectiveTransform(rect, dst)
        warped = cv2.warpPerspective(image, M, (TARGET_WIDTH, TARGET_HEIGHT))
    
    return warped


def align_label(image: np.ndarray, save_debug: bool = True) -> np.ndarray:
    """
    Main alignment function
    
    Args:
        image: Input BGR image
        save_debug: Whether to save debug images
        
    Returns:
        Aligned label image
    """
    print("Detecting label...")
    corners = find_label_contour(image)
    
    if corners is not None:
        print(f"Label found with corners:\n{corners}")
        
        if save_debug:
            # Save debug image with corners marked
            debug_img = image.copy()
            cv2.drawContours(debug_img, [corners], 0, (0, 255, 0), 3)
            for i, pt in enumerate(corners):
                cv2.circle(debug_img, tuple(pt), 8, (0, 0, 255), -1)
                cv2.putText(debug_img, str(i), tuple(pt), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
            save_image(debug_img, os.path.join(DEBUG_DIR, "debug_corners.jpg"))
        
        aligned = extract_and_straighten(image, corners)
        print(f"Alignment successful! Size: {aligned.shape}")
        return aligned
    
    else:
        print("WARNING: Could not detect label, using fallback...")
        h, w = image.shape[:2]
        if w > h:
            image = cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
        aligned = cv2.resize(image, (TARGET_WIDTH, TARGET_HEIGHT))
        return aligned
