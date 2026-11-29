"""BASELINE = cách làm thông thường (TV2): làm mờ Gaussian + ngưỡng toàn cục Otsu [Otsu 1979].
Lớp ít điểm ảnh hơn sau ngưỡng được coi là lỗi (lỗi chiếm diện tích nhỏ, có thể sáng hoặc tối)."""
import cv2
import numpy as np


def run_baseline(gray, blur_sigma=1.0):
    g = cv2.GaussianBlur(gray, (0, 0), blur_sigma) if blur_sigma > 0 else gray
    t, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    hi = g > t
    return hi if hi.sum() <= (~hi).sum() else ~hi
