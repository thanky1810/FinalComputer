# Tuyên bố thách thức

## A. Bối cảnh và thách thức
- **Tác vụ:** phân vùng (khoanh chính xác theo pixel) lỗi bề mặt thép cán nóng trên ảnh xám, phục vụ kiểm tra chất lượng bề mặt trong sản xuất.
- **Dữ liệu:** ảnh bề mặt thép thật có nhãn pixel (xem `data/README_data.md`); dev/eval tách biệt.
- **Thách thức C:** tương phản thấp giữa lỗi và nền (đo bằng CNR).
- **Kiểu hạn chế F:** ngưỡng toàn cục (Otsu) trên mức xám thô bỏ sót lỗi mờ và/hoặc nhận nhầm biến thiên chiếu sáng/kết cấu nền là lỗi; IoU tụt khi CNR giảm. (Biểu hiện thật sẽ do E1 xác nhận.)
- **Giả định thu hẹp:** ảnh xám, kích thước cố định, camera/khoảng cách cố định (loại góc nhìn & tỷ lệ); mỗi ảnh có đúng nhóm lỗi đã gán nhãn; không xét che khuất.

## B. Lý thuyết của giải pháp
- **Kỹ thuật P:** xem `docs/01_ly_thuyet_du_doan.md`.
- **Dự đoán điểm gãy:** `docs/du_doan_diem_gay.json` (sinh bằng `scripts/predict_break_point.py` trên tập dev; ghi nhận trước E2–E4).

## C. Tiêu chí kiểm chứng
- **Thước đo:** IoU (chính), Dice, precision, recall, F1, thời gian xử lý/ảnh; báo cáo theo tầng kèm khoảng tin cậy bootstrap 95%.
- **Baseline:** Gaussian + Otsu.
