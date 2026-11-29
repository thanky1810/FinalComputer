"""Chuẩn hóa dữ liệu thô -> data/processed (ảnh xám PNG, mask nhị phân, manifest.csv, strata_info.json).

Đầu vào : <raw>/images/*  và  <raw>/masks/*   (ảnh và mask cùng tên gốc, khác phần mở rộng được)
Đầu ra  : <out>/images/*.png, <out>/masks/*.png, <out>/manifest.csv, <out>/strata_info.json
Cột manifest: image, defect_type, cnr, stratum (1 nhẹ / 2 TB / 3 nặng), split (dev/eval)

Loại lỗi suy ra từ tiền tố tên file: In*=inclusion, Pa*=patch, Sc*=scratch (SD-saliency-900).
Nếu bộ dữ liệu của nhóm đặt tên khác, sửa hàm infer_type() bên dưới.
"""
import argparse
import sys
from pathlib import Path
import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common.io import save_json  # noqa: E402
from src.common.console import configure_console_utf8  # noqa: E402
from src.common.stratify import assign_strata, compute_cnr  # noqa: E402

EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}


def infer_type(stem):
    s = stem.lower()
    for pre, name in (("in", "inclusion"), ("pa", "patch"), ("sc", "scratch")):
        if s.startswith(pre):
            return name
    return "unknown"


def main():
    configure_console_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--out", default="data/processed")
    ap.add_argument("--dev-frac", type=float, default=0.3)
    ap.add_argument("--mode", choices=["global", "per_type"], default="per_type")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    raw, out = Path(a.raw), Path(a.out)
    imgs = {p.stem: p for p in sorted((raw / "images").iterdir()) if p.suffix.lower() in EXT}
    masks = {p.stem: p for p in sorted((raw / "masks").iterdir()) if p.suffix.lower() in EXT}
    stems = sorted(set(imgs) & set(masks))
    missing = sorted(set(imgs) ^ set(masks))
    if not stems:
        sys.exit("Không tìm thấy cặp ảnh/mask. Kiểm tra data/raw/images và data/raw/masks (cùng tên gốc).")
    if missing:
        print(f"CẢNH BÁO: {len(missing)} file không có cặp tương ứng, đã bỏ qua: {missing[:5]}...")

    (out / "images").mkdir(parents=True, exist_ok=True)
    (out / "masks").mkdir(parents=True, exist_ok=True)
    rows = []
    for s in stems:
        g = cv2.imread(str(imgs[s]), cv2.IMREAD_GRAYSCALE)
        m = cv2.imread(str(masks[s]), cv2.IMREAD_GRAYSCALE) > 127
        if g.shape != m.shape:
            m = cv2.resize(m.astype(np.uint8), (g.shape[1], g.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
        cnr = compute_cnr(g, m)
        if np.isnan(cnr):
            print(f"Bỏ qua {s}: mask rỗng hoặc không tính được CNR")
            continue
        cv2.imwrite(str(out / "images" / f"{s}.png"), g)
        cv2.imwrite(str(out / "masks" / f"{s}.png"), (m * 255).astype(np.uint8))
        rows.append({"image": f"{s}.png", "defect_type": infer_type(s), "cnr": cnr,
                     "area_frac": float(m.mean())})
    df = pd.DataFrame(rows)

    df["stratum"], info = assign_strata(df["cnr"].values, df["defect_type"].values, mode=a.mode)

    rng = np.random.default_rng(a.seed)
    df["split"] = "eval"
    for _, idx in df.groupby(["defect_type", "stratum"]).groups.items():
        idx = list(idx)
        if len(idx) < 2:
            continue
        rng.shuffle(idx)
        n_dev = max(1, int(round(a.dev_frac * len(idx))))
        df.loc[idx[:n_dev], "split"] = "dev"

    df.to_csv(out / "manifest.csv", index=False)
    save_json({"mode": a.mode, "cut_points": info, "seed": a.seed, "dev_frac": a.dev_frac,
               "note": "Tầng 1=nhẹ (CNR cao), 2=trung bình, 3=nặng (CNR thấp). CNR đo bằng nhãn chuẩn, chỉ để phân tầng."},
              out / "strata_info.json")

    print(f"\nTổng {len(df)} ảnh -> {out}")
    print(df.groupby(["split", "stratum"]).size().unstack(fill_value=0))
    print("\nLoại lỗi theo tầng:")
    print(df.groupby(["stratum", "defect_type"]).size().unstack(fill_value=0))
    print("\nNgưỡng CNR:", info)


if __name__ == "__main__":
    main()
