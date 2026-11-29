"""Sinh dữ liệu GIẢ LẬP chỉ để kiểm tra mã chạy được (smoke test). KHÔNG dùng cho báo cáo.
Sinh ảnh giống thép (nền kết cấu + chiếu sáng không đều) + 3 loại lỗi với độ tương phản thay đổi."""
import argparse
from pathlib import Path
import cv2
import numpy as np


def make_one(rng, kind, contrast):
    h = w = 200
    noise = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2)
    noise /= noise.std()
    yy, xx = np.mgrid[0:h, 0:w]
    illum = 15 * np.sin(xx / 60.0 + rng.uniform(0, 6)) + 10 * np.cos(yy / 70.0 + rng.uniform(0, 6))
    img = 120 + illum + 8 * noise
    mask = np.zeros((h, w), np.uint8)
    if kind == "scratch":
        pts = np.array([[rng.integers(10, 60), rng.integers(10, 190)],
                        [rng.integers(80, 120), rng.integers(10, 190)],
                        [rng.integers(140, 190), rng.integers(10, 190)]], np.int32)
        cv2.polylines(mask, [pts], False, 255, thickness=int(rng.integers(2, 4)))
    elif kind == "patch":
        c = (int(rng.integers(50, 150)), int(rng.integers(50, 150)))
        cv2.ellipse(mask, c, (int(rng.integers(18, 40)), int(rng.integers(12, 30))), float(rng.integers(0, 180)), 0, 360, 255, -1)
    else:
        for _ in range(int(rng.integers(3, 8))):
            c = (int(rng.integers(20, 180)), int(rng.integers(20, 180)))
            cv2.circle(mask, c, int(rng.integers(3, 7)), 255, -1)
    soft = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 1.0)
    sign = rng.choice([-1, 1])
    img = img + sign * contrast * 8 * soft  # contrast ~ CNR (nhiễu nền 8)
    return np.clip(img, 0, 255).astype(np.uint8), mask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/demo/raw")
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    out = Path(a.out)
    (out / "images").mkdir(parents=True, exist_ok=True)
    (out / "masks").mkdir(parents=True, exist_ok=True)
    kinds = [("scratch", "Sc"), ("patch", "Pa"), ("inclusion", "In")]
    for i in range(a.n):
        kind, pre = kinds[i % 3]
        contrast = float(np.exp(rng.uniform(np.log(0.5), np.log(5.0))))
        img, mask = make_one(rng, kind, contrast)
        cv2.imwrite(str(out / "images" / f"{pre}_{i:04d}.png"), img)
        cv2.imwrite(str(out / "masks" / f"{pre}_{i:04d}.png"), mask)
    print(f"Đã sinh {a.n} ảnh DEMO tại {out}  (chỉ để kiểm thử mã, không dùng cho báo cáo)")


if __name__ == "__main__":
    main()
