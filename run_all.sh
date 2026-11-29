#!/usr/bin/env bash
# Chạy từng giai đoạn để giữ dự đoán điểm gãy trước khi mở E2-E4.
# Cách dùng: bash run_all.sh prepare
#            (kiểm tra/commit dự đoán), sau đó bash run_all.sh experiments
set -e
STAGE=${1:-prepare}
DATA=${2:-data/processed}

if [ "$STAGE" = "prepare" ]; then
  python scripts/prepare_data.py --raw data/raw --out "$DATA" --mode per_type
  python scripts/predict_break_point.py --data "$DATA" --out docs/du_doan_diem_gay.json
  echo "Hãy kiểm tra và ghi nhận docs/du_doan_diem_gay.json trước khi chạy E2-E4."
elif [ "$STAGE" = "experiments" ]; then
  if [ ! -f docs/du_doan_diem_gay.json ]; then
    echo "Thiếu docs/du_doan_diem_gay.json. Chạy 'bash run_all.sh prepare' trước." >&2
    exit 1
  fi
  python experiments/run_e1.py --data "$DATA"
  python experiments/run_e2.py --data "$DATA"
  python experiments/run_e3.py --data "$DATA"
  python experiments/run_e4.py --data "$DATA"
else
  echo "Cách dùng: bash run_all.sh [prepare|experiments] [data/processed]" >&2
  exit 2
fi
