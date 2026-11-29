"""E1 - Chứng cứ thách thức (TV2): chạy BASELINE trên tập đánh giá đã phân tầng.
Xuất: bảng theo tầng, bảng kiểm tra yếu tố gây nhiễu (loại lỗi/diện tích mỗi tầng), tương quan CNR~IoU, ảnh hỏng điển hình."""
import numpy as np
from scipy.stats import spearmanr
from _util import ROOT, parse_args  # noqa: F401
from src.baseline.baseline import run_baseline
from src.common.io import load_manifest, read_gray, read_mask, save_json
from src.common.metrics import summarize_by_stratum
from src.common.runner import evaluate
from src.common.viz import overlay, show_row


def main():
    a = parse_args("E1")
    out = ROOT / a.out / "e1_chung_cu"
    out.mkdir(parents=True, exist_ok=True)
    ev = load_manifest(a.data, split="eval")
    res = evaluate(ev, run_baseline, "baseline")
    res.to_csv(out / "e1_per_image.csv", index=False)

    summ = summarize_by_stratum(res)
    summ.to_csv(out / "e1_baseline_by_stratum.csv", index=False)
    print("\n== E1: Baseline theo tầng (tầng 1 nhẹ -> 3 nặng) ==\n", summ.round(3).to_string(index=False))

    # Kiểm tra yếu tố gây nhiễu: các chiều khó khác có gần như cố định giữa các tầng không?
    ev2 = ev.copy()
    comp = ev2.groupby("stratum").agg(n=("image", "count"), cnr_median=("cnr", "median"),
                                      area_frac_mean=("area_frac", "mean")) if "area_frac" in ev2 else \
        ev2.groupby("stratum").agg(n=("image", "count"), cnr_median=("cnr", "median"))
    types = ev2.groupby(["stratum", "defect_type"]).size().unstack(fill_value=0)
    comp.to_csv(out / "e1_confound_check.csv")
    types.to_csv(out / "e1_type_by_stratum.csv")
    print("\nKiểm tra yếu tố gây nhiễu:\n", comp.round(3).to_string(), "\n\nLoại lỗi theo tầng:\n", types.to_string())

    by_type = res.groupby(["defect_type", "stratum"])["iou"].agg(["mean", "count"]).round(3)
    by_type.to_csv(out / "e1_iou_by_type_and_stratum.csv")
    print("\nIoU baseline theo (loại lỗi, tầng):\n", by_type.to_string())

    rho, pval = spearmanr(res["cnr"], res["iou"])
    save_json({"spearman_cnr_vs_iou": float(rho), "p_value": float(pval), "n": int(len(res))}, out / "e1_correlation.json")
    print(f"\nSpearman(CNR, IoU) = {rho:.3f} (p={pval:.2g})  -> dương và lớn = baseline tụt khi C nặng")

    # >=3 ảnh hỏng điển hình ở tầng nặng + 1 ảnh tầng nhẹ để đối chiếu
    worst = res[res["stratum"] == 3].nsmallest(3, "iou")
    best1 = res[res["stratum"] == 1].nlargest(1, "iou")
    for tag, d in (("hong_tang3", worst), ("doi_chieu_tang1", best1)):
        for r in d.itertuples(index=False):
            row = ev[ev["image"] == r.image].iloc[0]
            g, gt = read_gray(row.image_path), read_mask(row.mask_path)
            pr = run_baseline(g)
            show_row([g, gt.astype(np.uint8) * 255, overlay(g, gt, pr)],
                     [f"{r.image} (CNR={r.cnr:.2f})", "Nhãn chuẩn", f"Baseline IoU={r.iou:.2f}\nxanh lá=đúng, đỏ=thừa, xanh dương=sót"],
                     out / f"{tag}_{r.image}")
    print(f"\nĐã lưu kết quả vào {out}")


if __name__ == "__main__":
    main()
