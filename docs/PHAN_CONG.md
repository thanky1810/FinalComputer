# Phân công 5 thành viên (khớp với mã nguồn đã có)

Mã khung đã viết sẵn; mỗi người **chạy trên dữ liệu thật, hiểu từng dòng phần mình, chỉnh nếu cần và viết báo cáo phần mình**. Thuyết trình + Q&A chiếm 50% điểm nên MỌI người phải giải thích được toàn bộ pipeline.

| TV | Vai trò | File sở hữu | Mục báo cáo | Nhánh |
|----|---------|-------------|-------------|-------|
| TV1 | Dữ liệu, phân tầng, tuyên bố A, nhóm trưởng | `data/`, `scripts/prepare_data.py`, `scripts/make_demo_data.py`, `src/common/stratify.py`, `docs/00_*` | 1, 2 | `tv1-data` |
| TV2 | Baseline + E1 | `src/baseline/`, `experiments/run_e1.py`, `results/e1_*` | 3, 4 | `tv2-baseline` |
| TV3 | Lý thuyết P + dự đoán điểm gãy | `src/proposed/`, `scripts/predict_break_point.py`, `docs/01_*`, `docs/du_doan_diem_gay.json` | 5, 6 | `tv3-method` |
| TV4 | Đo lường + E2 + E3 | `src/common/{io,metrics,runner,viz,degrade}.py`, `experiments/run_e2.py`, `run_e3.py`, `results/e2_*`, `e3_*`, `intermediate/` | 7, 8 (E2/E3) | `tv4-experiments` |
| TV5 | E4 + tổng hợp báo cáo + slide + tài liệu tham khảo | `experiments/run_e4.py`, `results/e4_*`, `docs/report/`, `docs/slides/`, `docs/references.md` | 8 (E4), 9, 10, 11, 12 | `tv5-report` |

## Việc cụ thể
**TV1:** tải dữ liệu thật vào `data/raw/`; xác minh giấy phép + trích dẫn bài gốc; chạy `prepare_data.py` (xem số ảnh mỗi tầng, kiểm tra tầng có đủ ảnh); điền `data/README_data.md`; viết Mục 1–2; xác nhận nhãn (xem 20 ảnh bằng mắt, loại ảnh nhãn lỗi); quản lý repo.
**TV2:** chạy E1; xem tầng 1 vs 3 baseline có thực sự tụt không (nếu KHÔNG → báo nhóm ngay: đề tài quá đơn giản, phải đổi dữ liệu/C); chọn ≥3 ảnh hỏng; lập luận nguyên nhân là C (dùng `e1_confound_check.csv`, `e1_type_by_stratum.csv`, `e1_correlation.json`); viết Mục 3 (≥3 công trình liên quan) và Mục 4.
**TV3:** chạy `predict_break_point.py` trên dev và COMMIT trước E2–E4; hiểu và viết lại lý thuyết Mục 5; viết Mục 6; chỉ ra phần nhóm tự thêm so với tài liệu.
**TV4:** chạy E2 (chọn tham số trên dev), E3; đọc `e3_benefit_lost_ratio.csv` để kết luận thành phần nào chịu lực; chèn ảnh trung gian; viết Mục 7 và phần E2/E3 của Mục 8.
**TV5:** chạy E4; đối chiếu dự đoán; tổng hợp báo cáo 6–15 trang; Mục 9 (nêu rõ giả định yếu nhất), 10, 11, 12 (IEEE ≥5 nguồn); slide + tập Q&A.

## Mốc thời gian gợi ý
Tuần 1: dữ liệu + baseline → Tuần 2: phân tầng + E1 (cổng kiểm tra: baseline phải tụt) → Tuần 3: lý thuyết + dự đoán (commit) → Tuần 4: E2, E3 → Tuần 5: E4 + viết báo cáo → Tuần 6: slide, Q&A, đóng gói nộp.
