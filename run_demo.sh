#!/usr/bin/env bash
# Chạy thử TOÀN BỘ pipeline trên dữ liệu GIẢ LẬP (chỉ để kiểm tra mã; kết quả KHÔNG dùng cho báo cáo).
set -e
python scripts/make_demo_data.py --n 300
python scripts/prepare_data.py --raw data/demo/raw --out data/demo/processed
python scripts/predict_break_point.py --data data/demo/processed --out results_demo/du_doan.json
python experiments/run_e1.py --data data/demo/processed --out results_demo
python experiments/run_e2.py --data data/demo/processed --out results_demo
python experiments/run_e3.py --data data/demo/processed --out results_demo
python experiments/run_e4.py --data data/demo/processed --out results_demo --prediction results_demo/du_doan.json
echo "Xong. Xem results_demo/ (xóa thư mục này trước khi làm thật)."
