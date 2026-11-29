"""PHƯƠNG PHÁP ĐỀ XUẤT P (TV3).  Mỗi bước tách riêng để E3 (ablation) tắt được từng bước.

Ý tưởng: lỗi tương phản thấp bị chìm trong nhiễu/kết cấu nền. Thay vì ngưỡng trên mức xám thô,
ta (1) phẳng hóa nền (lọc thông thấp Gaussian rồi trừ), (2) chuẩn hóa theo độ lệch chuẩn nhiễu CỤC BỘ
(ảnh z-score) , (3) làm mịn ở thang của lỗi để tăng SNR (trung bình hóa N điểm giảm std nhiễu ~1/sqrt(N)),
(4) ngưỡng trễ hai mức (cùng ý tưởng hysteresis của Canny [Canny 1986]) trên |z| tính theo đơn vị sigma bền vững (MAD),
(5) lọc thành phần liên thông nhỏ.
"""
import cv2
import numpy as np
from skimage.filters import apply_hysteresis_threshold

DEFAULT_PARAMS = {
    "sigma_b": 20.0,       # sigma Gaussian ước lượng nền chậm (px)
    "sigma_n": 10.0,       # sigma cửa sổ ước lượng độ lệch chuẩn nhiễu cục bộ (px)
    "sigma_s": 1.5,        # sigma làm mịn ở thang của lỗi (px)
    "t_high": 3.0,         # ngưỡng cao (đơn vị: sigma bền vững của |z| đã làm mịn)
    "t_low_ratio": 0.5,    # ngưỡng thấp = t_low_ratio * t_high
    "min_area": 15,        # diện tích thành phần liên thông tối thiểu (px)
}
ABLATABLE = ("flatten", "normalize", "smooth", "hysteresis", "cleanup")
_EPS = 1e-6


def _mad(x):
    """Độ lệch chuẩn bền vững qua MAD (không bị lỗi kéo lệch)."""
    return float(1.4826 * np.median(np.abs(x - np.median(x))) + _EPS)


def flatten_background(g, sigma_b):
    return g - cv2.GaussianBlur(g, (0, 0), sigma_b)


def local_noise_normalize(r, sigma_n):
    s = _mad(r)
    rc = np.clip(r, -3 * s, 3 * s)  # cắt ngoại lai để vùng lỗi không làm phình sigma cục bộ
    m1 = cv2.GaussianBlur(rc, (0, 0), sigma_n)
    m2 = cv2.GaussianBlur(rc * rc, (0, 0), sigma_n)
    loc = np.sqrt(np.maximum(m2 - m1 * m1, 0))
    loc = np.maximum(loc, 0.5 * s)  # sàn: tránh chia cho số quá nhỏ ở vùng phẳng
    return r / loc


def clean_mask(m, min_area):
    m8 = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m8, connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= min_area
    return keep[lab]


def run_proposed(gray, params=None, ablate=(), return_stages=False):
    p = {**DEFAULT_PARAMS, **(params or {})}
    ablate = set(ablate)
    g = gray.astype(np.float32)
    stages = {"gray": gray}

    r = g - g.mean() if "flatten" in ablate else flatten_background(g, p["sigma_b"])
    stages["flattened"] = r

    z = r / _mad(r) if "normalize" in ablate else local_noise_normalize(r, p["sigma_n"])
    stages["zscore"] = z

    zs = z if "smooth" in ablate else cv2.GaussianBlur(z, (0, 0), p["sigma_s"])
    stages["smoothed"] = zs

    u = np.abs(zs - np.median(zs)) / _mad(zs)
    stages["u"] = u

    t_hi, t_lo = p["t_high"], p["t_high"] * p["t_low_ratio"]
    m = (u > t_hi) if "hysteresis" in ablate else apply_hysteresis_threshold(u, t_lo, t_hi)
    stages["thresholded"] = m

    if "cleanup" not in ablate:
        m = clean_mask(m, p["min_area"])
    stages["final"] = m
    return (m, stages) if return_stages else m
