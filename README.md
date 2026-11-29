# BTL Xử lý ảnh & Thị giác máy tính (121036) – Phân vùng lỗi bề mặt thép tương phản thấp

**Tác vụ:** phân vùng lỗi bề mặt thép cán nóng trên ảnh xám thật.
**Thách thức C:** tương phản thấp giữa lỗi và nền (đo bằng CNR).
**Baseline:** làm mờ Gaussian + ngưỡng Otsu toàn cục.
**Kỹ thuật P:** phẳng hóa nền → z-score nhiễu cục bộ → làm mịn thang lỗi → ngưỡng trễ trên sigma bền vững (MAD) → lọc thành phần nhỏ.

## 1. Cài đặt
```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Thử nhanh bằng dữ liệu GIẢ LẬP (kiểm tra mã chạy, không dùng cho báo cáo)
```bash
bash run_demo.sh
```

## 3. Chạy trên dữ liệu thật
1. Tải bộ ảnh thép thật có nhãn pixel (xem `data/README_data.md`), đặt vào:
   `data/raw/images/*` và `data/raw/masks/*` (ảnh và mask cùng tên gốc).
2. Trên Windows, chạy các lệnh bằng Git Bash hoặc WSL. Trước tiên tạo tập và ghi
   dự đoán điểm gãy; kiểm tra/lưu lại tệp dự đoán trước khi chạy E2-E4:
```bash
python scripts/prepare_data.py --mode per_type # cân bằng loại lỗi giữa 3 tầng, rồi tách dev/eval
python scripts/predict_break_point.py          # DỰ ĐOÁN điểm gãy -> docs/du_doan_diem_gay.json
git add docs/du_doan_diem_gay.json && git commit -m "docs: dự đoán điểm gãy (trước E2-E4)"
python experiments/run_e1.py                   # E1: baseline theo tầng  -> results/e1_chung_cu
python experiments/run_e2.py                   # E2: khảo sát tham số (dev) -> results/e2_tham_so, results/intermediate
python experiments/run_e3.py                   # E3: ablation (eval)       -> results/e3_ablation
python experiments/run_e4.py                   # E4: điểm gãy              -> results/e4_diem_gay
```
**Thứ tự quan trọng:** dự đoán điểm gãy phải được commit TRƯỚC khi chạy E2–E4 (đề yêu cầu viết dự đoán trước thí nghiệm). Tham số của P chỉ được chọn ở E2 trên tập phát triển.
Phân tầng mặc định dùng tam phân vị CNR riêng theo từng loại lỗi để tránh loại lỗi làm
lệch kết quả so sánh giữa các tầng. Ngưỡng tương ứng được ghi trong `strata_info.json`.
`bash run_all.sh prepare` chỉ tạo dữ liệu và dự đoán; sau khi kiểm tra/ghi nhận dự đoán,
`bash run_all.sh experiments` mới chạy E1-E4. Demo lưu dự đoán riêng trong `results_demo/`
và không ghi đè tệp dự đoán của dữ liệu thật.

## 4. Cấu trúc
```
data/raw/          ảnh + mask thật (không commit nếu nặng)      scripts/   prepare_data, predict_break_point, make_demo_data
data/demo/raw/     dữ liệu giả lập để thử mã                    experiments/ run_e1..e4
data/processed/    sinh ra bởi prepare_data (manifest.csv…)     src/common, src/baseline, src/proposed
docs/              tuyên bố, lý thuyết, báo cáo Word, slide     results/   kết quả E1–E4 + ảnh trung gian
```
Phân công và quy tắc Git: `docs/PHAN_CONG.md`, `CONTRIBUTING.md`.
"# FinalComputer" 
"# FinalComputer" 
"# FinalComputer" 
"# FinalComputer" 
