"""DỰ ĐOÁN điểm gãy (TV3) - CHẠY VÀ COMMIT TRƯỚC KHI CHẠY E2/E3/E4. Chỉ dùng tập PHÁT TRIỂN.

Lập luận (xem docs/01_ly_thuyet_du_doan.md):
  Sau chuẩn hóa z-score, lỗi có độ tương phản CNR (đơn vị sigma nhiễu). Làm mịn Gaussian sigma_s
  làm đỉnh lỗi suy giảm hệ số A(w) và hạ sigma nhiễu xuống 1/G_eff.
  P phát hiện được khi  CNR * A  >=  t_high / G_eff   =>   CNR* = t_high / (G_eff * A)
  - Nhiễu trắng lý tưởng: G = 2*sqrt(pi)*sigma_s.  Nhiễu nền thật có tương quan => G_eff < G (đo trên dev).
  - A(w) = erf( w / (2*sqrt(2)*sigma_s) ) với w = bề rộng hiệu dụng của lỗi (suy từ mask dev).
"""
import argparse
import datetime
import sys
from math import erf, pi, sqrt
from pathlib import Path
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common.io import load_manifest, read_gray, read_mask, save_json  # noqa: E402
from src.common.console import configure_console_utf8  # noqa: E402
from src.proposed.method import DEFAULT_PARAMS, _mad, flatten_background, local_noise_normalize  # noqa: E402


def main():
    configure_console_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed")
    ap.add_argument("--out", default="docs/du_doan_diem_gay.json")
    a = ap.parse_args()
    p = DEFAULT_PARAMS
    df = load_manifest(a.data, split="dev")
    gains, widths = [], []
    for r in df.itertuples(index=False):
        g = read_gray(r.image_path).astype(np.float32)
        m = read_mask(r.mask_path)
        z = local_noise_normalize(flatten_background(g, p["sigma_b"]), p["sigma_n"])
        zs = cv2.GaussianBlur(z, (0, 0), p["sigma_s"])
        bg = ~(cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
        if bg.sum() < 100:
            continue
        gains.append(_mad(z[bg]) / _mad(zs[bg]))
        dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 3)
        widths.append(2 * dt.max())
    G_eff = float(np.median(gains))
    G_white = 2 * sqrt(pi) * p["sigma_s"]
    A_each = [erf(w / (2 * sqrt(2) * p["sigma_s"])) for w in widths]
    A_med = float(np.median(A_each))
    pred = p["t_high"] / (G_eff * A_med)
    pred_white = p["t_high"] / (G_white * A_med)
    out = {
        "created": datetime.datetime.now().isoformat(timespec="seconds"),
        "note": "Dự đoán viết TRƯỚC khi chạy E2-E4, dùng tham số mặc định và chỉ tập dev.",
        "params": p, "n_dev_images": len(gains),
        "G_white": G_white, "G_eff_measured": G_eff, "A_median": A_med,
        "cnr_break_pred_white_noise": pred_white,
        "cnr_break_pred": pred,
        "tolerance_rel": 0.35,
    }
    save_json(out, a.out)
    print(out)
    print(f"\n==> Dự đoán: P ngừng hoạt động khi CNR ≈ {pred:.2f} (cận lý tưởng nhiễu trắng {pred_white:.2f}). "
          f"Đã ghi {a.out}. HÃY COMMIT FILE NÀY TRƯỚC KHI CHẠY E2-E4.")


if __name__ == "__main__":
    main()
