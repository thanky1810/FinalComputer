"""E2 - Khảo sát tham số (TV4). CHỈ dùng tập PHÁT TRIỂN. Chọn tham số tốt nhất -> best_params.json.
Xuất: lưới tham số, lát cắt từng tham số, ảnh so sánh song song, ảnh trung gian từng bước, khảo sát tham số baseline."""
import itertools
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _util import ROOT, parse_args  # noqa: F401
from src.baseline.baseline import run_baseline
from src.common.io import load_manifest, read_gray, read_mask, save_json
from src.common.runner import evaluate
from src.common.viz import overlay, show_row
from src.proposed.method import DEFAULT_PARAMS, run_proposed

GRID = {
    "sigma_s": [1.0, 2.0, 3.0, 4.0, 5.0],
    "t_high": [1.5, 2.0, 2.5, 3.0, 4.0],
    "sigma_b": [10.0, 20.0, 30.0],
}
SECONDARY_GRID = {
    "sigma_n": [5.0, 10.0, 20.0],
    "t_low_ratio": [0.25, 0.5, 0.75],
    "min_area": [5, 15, 30],
}


def main():
    a = parse_args("E2")
    out = ROOT / a.out / "e2_tham_so"
    inter = ROOT / a.out / "intermediate"
    out.mkdir(parents=True, exist_ok=True)
    inter.mkdir(parents=True, exist_ok=True)
    dev = load_manifest(a.data, split="dev")
    print(f"Tập phát triển: {len(dev)} ảnh")

    rows = []
    keys = list(GRID)
    for vals in itertools.product(*[GRID[k] for k in keys]):
        params = dict(zip(keys, vals))
        res = evaluate(dev, lambda im, p=params: run_proposed(im, p), "P")
        rows.append({**params, "iou": res["iou"].mean(), "f1": res["f1"].mean(),
                     **{f"iou_s{s}": res[res.stratum == s]["iou"].mean() for s in (1, 2, 3)}})
    grid = pd.DataFrame(rows)
    grid.to_csv(out / "e2_grid_dev.csv", index=False)
    best = grid.sort_values("iou", ascending=False).iloc[0]
    best_params = dict(DEFAULT_PARAMS)
    best_params.update({k: float(best[k]) for k in keys})

    secondary_rows = []
    for k, values in SECONDARY_GRID.items():
        candidates = []
        for value in values:
            params = {**best_params, k: value}
            res = evaluate(dev, lambda im, p=params: run_proposed(im, p), "P")
            row = {k: value, "iou": float(res["iou"].mean()),
                   **{f"iou_s{s}": float(res[res.stratum == s]["iou"].mean()) for s in (1, 2, 3)}}
            candidates.append(row)
            secondary_rows.append({"parameter": k, **row})
        selected = max(candidates, key=lambda row: row["iou"])
        best_params[k] = selected[k]

    secondary = pd.DataFrame(secondary_rows)
    secondary.to_csv(out / "e2_secondary_sweeps_dev.csv", index=False)
    save_json({"params": best_params, "dev_iou_primary_grid": float(best["iou"]),
               "note": "Chọn sigma_s, t_high, sigma_b bằng lưới; sau đó khảo sát từng tham số còn lại lần lượt trên tập dev. Không dùng tập eval để chọn tham số."},
              out / "best_params.json")
    print("\nTham số đã chọn trên dev:", best_params, f"IoU_primary_grid={best['iou']:.3f}")
    print("\nKhảo sát tham số thành phần còn lại:\n", secondary.round(3).to_string(index=False))

    # Lát cắt từng tham số (các tham số khác cố định ở giá trị tốt nhất)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.2))
    for ax, k in zip(axes, keys):
        others = {o: best_params[o] for o in keys if o != k}
        sl = grid.loc[np.all([np.isclose(grid[o], v) for o, v in others.items()], axis=0)].sort_values(k)
        for s, st in ((1, "tầng 1 nhẹ"), (2, "tầng 2"), (3, "tầng 3 nặng")):
            ax.plot(sl[k], sl[f"iou_s{s}"], "o-", label=st)
        ax.plot(sl[k], sl["iou"], "k--", label="trung bình")
        ax.set_xlabel(k)
        ax.set_ylabel("IoU (dev)")
        ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "e2_param_slices.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, len(SECONDARY_GRID), figsize=(12, 3.2))
    for ax, (k, values) in zip(axes, SECONDARY_GRID.items()):
        sl = secondary[secondary["parameter"] == k].sort_values(k)
        ax.plot(sl[k], sl["iou"], "o-", label="trung bình")
        for s in (1, 2, 3):
            ax.plot(sl[k], sl[f"iou_s{s}"], "o--", label=f"tầng {s}")
        ax.set_xlabel(k)
        ax.set_ylabel("IoU (dev)")
        ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "e2_secondary_sweeps.png", dpi=150)
    plt.close(fig)

    # Ảnh song song: mỗi tham số, 3 giá trị, trên 2 ảnh dev (1 tầng 3, 1 tầng 1)
    samples = [dev[dev.stratum == 3].iloc[0], dev[dev.stratum == 1].iloc[0]]
    for k, values in {**GRID, **SECONDARY_GRID}.items():
        vals = values[::max(1, len(values) // 3)][:3] if len(values) > 3 else values
        for s in samples:
            g, gt = read_gray(s.image_path), read_mask(s.mask_path)
            ims, tt = [g, gt.astype(np.uint8) * 255], [f"{s.image}\nCNR={s.cnr:.2f}", "Nhãn chuẩn"]
            for v in vals:
                pr = run_proposed(g, {**best_params, k: v})
                from src.common.metrics import seg_metrics
                ims.append(overlay(g, gt, pr))
                tt.append(f"{k}={v}\nIoU={seg_metrics(pr, gt)['iou']:.2f}")
            show_row(ims, tt, out / f"e2_visual_{k}_{s.image}")

    # Ảnh trung gian sau từng bước chính (mỗi tầng 1 ảnh)
    for st in (1, 2, 3):
        s = dev[dev.stratum == st].iloc[0]
        g, gt = read_gray(s.image_path), read_mask(s.mask_path)
        pr, stg = run_proposed(g, best_params, return_stages=True)
        norm = lambda x: np.clip((x - x.min()) / (np.ptp(x) + 1e-6) * 255, 0, 255).astype(np.uint8)
        show_row([g, norm(stg["flattened"]), norm(np.clip(stg["zscore"], -6, 6)), norm(np.clip(stg["smoothed"], -4, 4)),
                  norm(np.clip(stg["u"], 0, 8)), stg["thresholded"].astype(np.uint8) * 255, overlay(g, gt, pr)],
                 ["1. Ảnh gốc", "2. Phẳng hóa nền", "3. z-score cục bộ", "4. Làm mịn", "5. |u| (sigma bền vững)",
                  "6. Ngưỡng trễ", "7. Kết quả vs nhãn"], inter / f"stages_tang{st}_{s.image}", figsize_per=2.2)

    # Khảo sát tham số baseline (>=3 giá trị)
    brow = []
    for bs in (0.0, 1.0, 2.0, 3.0):
        r = evaluate(dev, lambda im, b=bs: run_baseline(im, b), f"baseline_sigma{bs}")
        brow.append({"blur_sigma": bs, "iou_dev": r["iou"].mean(),
                     **{f"iou_s{s}": r[r.stratum == s]["iou"].mean() for s in (1, 2, 3)}})
    pd.DataFrame(brow).to_csv(out / "e2_baseline_blur_sweep.csv", index=False)
    print("\nKhảo sát tham số baseline:\n", pd.DataFrame(brow).round(3).to_string(index=False))
    print(f"\nĐã lưu kết quả vào {out} và {inter}")


if __name__ == "__main__":
    main()
