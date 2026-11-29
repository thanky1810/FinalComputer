"""E4 - Kiểm tra điểm gãy (TV5): giảm tương phản lỗi có kiểm soát (lam: 1 -> 0) trên tập đánh giá cho đến khi P gãy.
So với dự đoán đã ghi trước ở docs/du_doan_diem_gay.json (chạy scripts/predict_break_point.py TRƯỚC KHI chạy E2-E4)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _util import ROOT, parse_args, tuned_params
from src.baseline.baseline import run_baseline
from src.common.degrade import attenuate_contrast
from src.common.io import load_json, load_manifest, read_gray, read_mask
from src.common.metrics import seg_metrics
from src.common.stratify import compute_cnr
from src.proposed.method import DEFAULT_PARAMS, run_proposed

LAMS = [1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]


def crossing(cnr, iou, level):
    """CNR (nội suy tuyến tính) tại đó đường iou(cnr) đi xuống dưới 'level' khi CNR giảm."""
    order = np.argsort(cnr)[::-1]
    c, v = np.asarray(cnr)[order], np.asarray(iou)[order]
    for i in range(1, len(c)):
        if v[i - 1] >= level > v[i]:
            return float(c[i - 1] + (level - v[i - 1]) * (c[i] - c[i - 1]) / (v[i] - v[i - 1]))
    return float("nan")


def cnr50(d, min_recall=0.5):
    """Interpolate CNR where half the eval images retain the specified per-image recall."""
    d = d.dropna(subset=["cnr_after"]).copy()
    d["det"] = (d["recall"] >= min_recall).astype(float)
    g = (d.groupby("lam", observed=True)
         .agg(cnr=("cnr_after", "median"), rate=("det", "mean"), n=("det", "size"))
         .sort_values("cnr"))
    c, r = g["cnr"].values, g["rate"].values
    for i in range(1, len(c)):
        if r[i - 1] < 0.5 <= r[i]:
            return float(c[i - 1] + (0.5 - r[i - 1]) * (c[i] - c[i - 1]) / (r[i] - r[i - 1])), g
    return float("nan"), g


def main():
    a = parse_args("E4", include_prediction=True)
    out = ROOT / a.out / "e4_diem_gay"
    out.mkdir(parents=True, exist_ok=True)
    tuned = tuned_params(a.out)
    ev = load_manifest(a.data, split="eval")
    methods = {"baseline": run_baseline,
               "P_mac_dinh": lambda im: run_proposed(im, DEFAULT_PARAMS),
               "P_da_chinh": lambda im: run_proposed(im, tuned)}

    rows = []
    for lam in LAMS:
        for r in ev.itertuples(index=False):
            g, gt = read_gray(r.image_path), read_mask(r.mask_path)
            gd = g if lam == 1.0 else attenuate_contrast(g, gt, lam)
            cnr = compute_cnr(gd, gt)
            for name, fn in methods.items():
                rows.append({"lam": lam, "image": r.image, "defect_type": r.defect_type, "cnr_after": cnr,
                             "method": name, **seg_metrics(fn(gd), gt)})
        print(f"lam={lam} xong")
    df = pd.DataFrame(rows)
    df.to_csv(out / "e4_per_image.csv", index=False)

    summ = df.groupby(["lam", "method"]).agg(iou=("iou", "mean"), f1=("f1", "mean"), cnr_median=("cnr_after", "median")).reset_index()
    summ.to_csv(out / "e4_summary.csv", index=False)
    piv = summ.pivot(index="lam", columns="method", values="iou").sort_index(ascending=False)
    cnr_med = summ.groupby("lam")["cnr_median"].first().sort_index(ascending=False)
    print("\n== E4: IoU theo lam (1=gốc) ==\n", pd.concat([cnr_med, piv], axis=1).round(3).to_string())

    # Điểm gãy: định nghĩa cố định TRƯỚC khi xem kết quả
    res = {}
    for m in ("P_mac_dinh", "P_da_chinh"):
        half = 0.5 * piv.loc[1.0, m]
        c50, curve = cnr50(df[df.method == m])
        curve.to_csv(out / f"e4_detection_curve_{m}.csv")
        res[m] = {"CNR50_phat_hien": c50,
                  "CNR_gay_nua_hieu_nang": crossing(cnr_med.values, piv[m].values, half),
                  "CNR_thua_baseline": float("nan")}
        diff = (piv[m] - piv["baseline"]).values
        for i in range(1, len(diff)):
            if diff[i - 1] > 0 >= diff[i]:
                res[m]["CNR_thua_baseline"] = float(cnr_med.values[i - 1] + diff[i - 1] * (cnr_med.values[i] - cnr_med.values[i - 1]) / (diff[i - 1] - diff[i]))
                break
    pred_path = Path(a.prediction) if a.prediction else ROOT / "docs" / "du_doan_diem_gay.json"
    pred = load_json(pred_path)
    pd.DataFrame(res).T.to_csv(out / "e4_break_points.csv")
    print("\nĐiểm gãy quan sát (đơn vị CNR):\n", pd.DataFrame(res).T.round(3).to_string())
    if pred:
        print(f"\nDự đoán (ghi lúc {pred['created']}): CNR* = {pred['cnr_break_pred']:.2f} (±{pred['tolerance_rel']*100:.0f}%)")
        obs = res["P_mac_dinh"]["CNR50_phat_hien"]
        if not np.isnan(obs):
            err = (obs - pred["cnr_break_pred"]) / pred["cnr_break_pred"]
            print(f"Quan sát (P mặc định, CNR50 = CNR tại đó 50% lỗi được phát hiện) = {obs:.2f} -> sai lệch tương đối {err*100:+.0f}%  "
                  f"=> {'ĐÚNG trong dung sai' if abs(err) <= pred['tolerance_rel'] else 'LỆCH ngoài dung sai: phải giải thích vì sao ở Mục 9'}")
    else:
        print("\n[!] Chưa có docs/du_doan_diem_gay.json - chạy scripts/predict_break_point.py trước (và commit trước khi chạy E2-E4).")

    fig, ax = plt.subplots(figsize=(6.5, 4))
    for m, st in (("baseline", "s--"), ("P_mac_dinh", "o-"), ("P_da_chinh", "^-")):
        ax.plot(cnr_med.values, piv[m].values, st, label=m)
    if pred:
        ax.axvline(pred["cnr_break_pred"], color="gray", ls=":", label="dự đoán điểm gãy")
    ax.set_xlabel("CNR trung vị của tập sau khi giảm tương phản (thấp = C nặng)")
    ax.set_ylabel("IoU trung bình (eval)")
    ax.invert_xaxis()
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "e4_curve.png", dpi=150)
    plt.close(fig)
    print(f"\nĐã lưu kết quả vào {out}")


if __name__ == "__main__":
    main()
