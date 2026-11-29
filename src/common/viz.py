"""Hàm vẽ dùng chung."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def overlay(gray, gt, pred):
    """Ảnh RGB: xanh lá = đúng (TP), đỏ = dương tính giả (FP), xanh dương = bỏ sót (FN)."""
    rgb = np.stack([gray] * 3, -1).astype(np.float32)
    gt, pred = np.asarray(gt, bool), np.asarray(pred, bool)
    for m, col in (((pred & gt), (0, 255, 0)), ((pred & ~gt), (255, 0, 0)), ((~pred & gt), (0, 120, 255))):
        rgb[m] = 0.45 * rgb[m] + 0.55 * np.array(col, np.float32)
    return rgb.clip(0, 255).astype(np.uint8)


def show_row(images, titles, path, figsize_per=2.6):
    n = len(images)
    fig, axes = plt.subplots(1, n, figsize=(figsize_per * n, figsize_per + 0.4))
    axes = np.atleast_1d(axes)
    for ax, im, t in zip(axes, images, titles):
        ax.imshow(im, cmap="gray" if im.ndim == 2 else None)
        ax.set_title(t, fontsize=8)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
