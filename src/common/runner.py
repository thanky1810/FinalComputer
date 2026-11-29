"""Chạy một phương pháp trên một tập ảnh và trả về bảng chỉ số theo từng ảnh."""
import time
import pandas as pd
from .io import read_gray, read_mask
from .metrics import seg_metrics


def evaluate(df, method_fn, name):
    rows = []
    for r in df.itertuples(index=False):
        img, gt = read_gray(r.image_path), read_mask(r.mask_path)
        t0 = time.perf_counter()
        pred = method_fn(img)
        ms = (time.perf_counter() - t0) * 1000
        m = seg_metrics(pred, gt)
        rows.append({"image": r.image, "defect_type": r.defect_type, "stratum": r.stratum,
                     "cnr": r.cnr, "method": name, "ms": ms, **m})
    return pd.DataFrame(rows)
