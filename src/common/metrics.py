"""Thước đo phân vùng + tổng hợp theo tầng (TV4)."""
import numpy as np


def seg_metrics(pred, gt):
    p, g = np.asarray(pred, bool), np.asarray(gt, bool)
    tp = float((p & g).sum())
    fp = float((p & ~g).sum())
    fn = float((~p & g).sum())
    union = tp + fp + fn
    iou = tp / union if union > 0 else 1.0
    dice = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) > 0 else 1.0
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    return {"iou": iou, "dice": dice, "precision": prec, "recall": rec, "f1": f1}


def bootstrap_ci(values, n_boot=2000, alpha=0.05, seed=0):
    """Khoảng tin cậy bootstrap của trung bình."""
    v = np.asarray(values, float)
    if len(v) == 0:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    means = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
    return (float(np.quantile(means, alpha / 2)), float(np.quantile(means, 1 - alpha / 2)))


def summarize_by_stratum(df, metric_cols=("iou", "dice", "precision", "recall", "f1")):
    """df: một dòng/ảnh, có cột stratum + các cột metric. Trả về bảng theo tầng + 'tất cả'."""
    import pandas as pd
    rows = []
    groups = [(str(s), d) for s, d in df.groupby("stratum")] + [("all", df)]
    for name, d in groups:
        row = {"stratum": name, "n": len(d)}
        for c in metric_cols:
            row[c] = d[c].mean()
        lo, hi = bootstrap_ci(d["iou"].values)
        row["iou_ci_lo"], row["iou_ci_hi"] = lo, hi
        if "ms" in d:
            row["ms_per_img"] = d["ms"].mean()
        rows.append(row)
    return pd.DataFrame(rows)
