"""E3 - Loại bỏ thành phần (ablation) (TV4): tắt từng bước của P, giữ nguyên phần còn lại, đo lại trên tập ĐÁNH GIÁ."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _util import ROOT, parse_args, tuned_params
from src.baseline.baseline import run_baseline
from src.common.io import load_manifest
from src.common.metrics import summarize_by_stratum
from src.common.runner import evaluate
from src.proposed.method import ABLATABLE, run_proposed


def main():
    a = parse_args("E3")
    out = ROOT / a.out / "e3_ablation"
    out.mkdir(parents=True, exist_ok=True)
    params = tuned_params(a.out)
    ev = load_manifest(a.data, split="eval")

    variants = {"baseline": lambda im: run_baseline(im), "P_day_du": lambda im: run_proposed(im, params)}
    for comp in ABLATABLE:
        variants[f"P_bo_{comp}"] = lambda im, c=comp: run_proposed(im, params, ablate=[c])

    allres, table = [], []
    for name, fn in variants.items():
        r = evaluate(ev, fn, name)
        allres.append(r)
        s = summarize_by_stratum(r)
        s.insert(0, "method", name)
        table.append(s)
    pd.concat(allres).to_csv(out / "e3_per_image.csv", index=False)
    tab = pd.concat(table)
    tab.to_csv(out / "e3_by_stratum.csv", index=False)

    piv = tab.pivot(index="method", columns="stratum", values="iou").reindex(list(variants))
    base, full = piv.loc["baseline"], piv.loc["P_day_du"]
    delta = piv.sub(full, axis=1)
    # tỷ lệ phần lợi ích (P so với baseline) bị mất khi bỏ thành phần: ~1 nghĩa là thành phần đó là thứ đang giải C
    lost = (full - piv) / (full - base).replace(0, np.nan)
    piv.round(3).to_csv(out / "e3_iou_pivot.csv")
    delta.round(3).to_csv(out / "e3_delta_vs_full.csv")
    lost.round(3).to_csv(out / "e3_benefit_lost_ratio.csv")
    print("\n== E3: IoU theo tầng ==\n", piv.round(3).to_string())
    print("\nTỷ lệ lợi ích bị mất khi bỏ thành phần (≈1 => thành phần chịu lực; ≈0 => không giải C):\n", lost.round(2).to_string())

    fig, ax = plt.subplots(figsize=(9, 4))
    cols = [c for c in piv.columns if c in ("1", "2", "3")]
    w = 0.8 / len(cols)
    for i, c in enumerate(cols):
        ax.bar(np.arange(len(piv)) + i * w, piv[c], w, label=f"tầng {c}")
    ax.set_xticks(np.arange(len(piv)) + w * (len(cols) - 1) / 2)
    ax.set_xticklabels(piv.index, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("IoU (eval)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "e3_ablation_bars.png", dpi=150)
    plt.close(fig)
    print(f"\nĐã lưu kết quả vào {out}")


if __name__ == "__main__":
    main()
