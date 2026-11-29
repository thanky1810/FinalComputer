# Nguồn gốc dữ liệu (TV1 điền khi đã tải dữ liệu thật)

Ứng viên (ảnh thép thật có nhãn pixel; đã tra cứu qua tài liệu, CHƯA xác minh link tải và giấy phép):
- SD-saliency-900: 900 ảnh 200×200, thép cán nóng, 3 loại lỗi (patch, inclusion, scratch), nhãn pixel; đặc trưng tương phản thấp, nền nhiễu.
- Magnetic tile: 1344 ảnh có nhãn pixel; nền kết cấu phức tạp, ánh sáng ngẫu nhiên.
- KHÔNG dùng DAGM 2007: ảnh sinh nhân tạo (vi phạm yêu cầu ảnh thực).

1. **Nguồn:** (tên bộ dữ liệu, trích dẫn IEEE bài gốc, link tải, giấy phép, ngày tải)
2. **Quy mô:** tổng __ ảnh; dev = __; eval = __ (sinh bởi `scripts/prepare_data.py`, tách biệt, seed=0)
3. **Cách C xuất hiện / thước đo:** CNR = |mean(lỗi) − mean(vành nền 3–15 px quanh lỗi)| / std(vành nền). CNR thấp = C nặng.
4. **Phân tầng:** tam phân vị CNR riêng theo từng loại lỗi (để cân bằng loại lỗi giữa các tầng) → tầng 1 nhẹ / 2 trung bình / 3 nặng; các ngưỡng ghi ở `data/processed/strata_info.json`.
5. **Nhãn chuẩn:** (ai gán, quy ước) – lấy theo tác giả bộ dữ liệu; ghi rõ nếu nhóm tự sửa.

Loại lỗi được suy từ tiền tố tên file (In/Pa/Sc). Nếu tên file khác, sửa `infer_type()` trong `scripts/prepare_data.py`.
