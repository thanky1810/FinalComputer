"""Đọc ảnh/mask/manifest dùng chung."""
import json
from pathlib import Path
import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def read_gray(path):
    img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(path)
    return img


def read_mask(path):
    m = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if m is None:
        raise FileNotFoundError(path)
    return m > 127


def load_manifest(data_dir, split=None, stratum=None):
    """Đọc manifest.csv của một thư mục dữ liệu đã chuẩn bị (xem scripts/prepare_data.py)."""
    data_dir = Path(data_dir)
    df = pd.read_csv(data_dir / "manifest.csv")
    df["image_path"] = [str(data_dir / "images" / f) for f in df["image"]]
    df["mask_path"] = [str(data_dir / "masks" / f) for f in df["image"]]
    if split is not None:
        df = df[df["split"] == split]
    if stratum is not None:
        df = df[df["stratum"] == stratum]
    return df.reset_index(drop=True)


def load_json(path, default=None):
    path = Path(path)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def save_json(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
