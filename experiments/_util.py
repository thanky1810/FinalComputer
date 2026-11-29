import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.io import load_json  # noqa: E402
from src.common.console import configure_console_utf8  # noqa: E402
from src.proposed.method import DEFAULT_PARAMS  # noqa: E402


def parse_args(desc, include_prediction=False):
    configure_console_utf8()
    ap = argparse.ArgumentParser(description=desc)
    ap.add_argument("--data", default="data/processed", help="thư mục dữ liệu đã chuẩn bị")
    ap.add_argument("--out", default="results", help="thư mục gốc lưu kết quả")
    if include_prediction:
        ap.add_argument("--prediction", default=None, help="tệp JSON dự đoán điểm gãy")
    return ap.parse_args()


def tuned_params(out_root):
    """Tham số đã chọn trên tập phát triển ở E2 (nếu chưa chạy E2 thì dùng mặc định)."""
    d = load_json(Path(out_root) / "e2_tham_so" / "best_params.json")
    if d is None:
        print("[!] Chưa có best_params.json (chạy run_e2.py trước). Tạm dùng tham số mặc định.")
        return dict(DEFAULT_PARAMS)
    return {**DEFAULT_PARAMS, **d["params"]}
