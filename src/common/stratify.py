"""Đo cường độ thách thức C (tương phản thấp) và phân tầng. (TV1 + TV4)

CNR (contrast-to-noise ratio) của một lỗi:
    CNR = | mean(vùng lỗi) - mean(vành nền quanh lỗi) | / std(vành nền quanh lỗi)
CNR càng THẤP => lỗi càng khó thấy => C càng NẶNG.
CNR dùng nhãn chuẩn (mask) nên CHỈ để đo/phân tầng dữ liệu, không bao giờ được dùng trong phương pháp.
"""
import cv2
import numpy as np


def _ellipse(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def compute_cnr(gray, mask, ring_inner=3, ring_outer=15):
    mask = np.asarray(mask, bool)
    if mask.sum() == 0:
        return float("nan")
    m = mask.astype(np.uint8)
    outer = cv2.dilate(m, _ellipse(ring_outer)) > 0
    inner = cv2.dilate(m, _ellipse(ring_inner)) > 0
    ring = outer & ~inner
    if ring.sum() < 20:
        return float("nan")
    g = gray.astype(np.float32)
    return float(abs(g[mask].mean() - g[ring].mean()) / (g[ring].std() + 1e-6))


def assign_strata(cnr, defect_type=None, mode="global"):
    """Chia 3 tầng theo tam phân vị của CNR.
    Tầng 1 = nhẹ (CNR cao), 2 = trung bình, 3 = nặng (CNR thấp).
    mode='global': 1 cặp ngưỡng chung cho cả bộ ảnh.
    mode='per_type': tam phân vị riêng cho từng loại lỗi (cân bằng loại lỗi giữa các tầng).
    Trả về (mảng tầng, dict ngưỡng)."""
    import pandas as pd
    cnr = pd.Series(np.asarray(cnr, float))
    strata = pd.Series(2, index=cnr.index, dtype=int)
    info = {}
    if mode == "per_type" and defect_type is not None:
        groups = pd.Series(np.asarray(defect_type)).groupby(lambda i: str(defect_type[i]))
        index_groups = {k: v.index for k, v in groups}
    else:
        index_groups = {"all": cnr.index}
    for name, idx in index_groups.items():
        c = cnr.loc[idx]
        q1, q2 = c.quantile(1 / 3), c.quantile(2 / 3)
        info[name] = {"cnr_q33": float(q1), "cnr_q67": float(q2), "n": int(len(c))}
        strata.loc[idx[c <= q1]] = 3
        strata.loc[idx[(c > q1) & (c <= q2)]] = 2
        strata.loc[idx[c > q2]] = 1
    return strata.values, info
