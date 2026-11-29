"""Làm nặng C có kiểm soát (dùng cho E4): giảm tương phản của lỗi về phía nền cục bộ."""
import cv2
import numpy as np


def estimate_local_background(gray, mask, sigma=8.0):
    g = gray.astype(np.float32)
    w = (~np.asarray(mask, bool)).astype(np.float32)
    num = cv2.GaussianBlur(g * w, (0, 0), sigma)
    den = cv2.GaussianBlur(w, (0, 0), sigma)
    fallback = g[w > 0].mean() if (w > 0).any() else g.mean()
    return np.where(den > 1e-3, num / np.maximum(den, 1e-3), fallback).astype(np.float32)


def attenuate_contrast(gray, mask, lam, sigma=8.0):
    """lam=1: ảnh gốc; lam=0: lỗi bị 'xóa' hoàn toàn (bằng nền cục bộ)."""
    mask = np.asarray(mask, bool)
    g = gray.astype(np.float32)
    bg = estimate_local_background(gray, mask, sigma)
    out = g.copy()
    out[mask] = bg[mask] + lam * (g[mask] - bg[mask])
    return np.clip(np.round(out), 0, 255).astype(np.uint8)
