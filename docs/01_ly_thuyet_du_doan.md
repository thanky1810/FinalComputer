# Lý thuyết của P và dự đoán điểm gãy (TV3 phụ trách; mọi thành viên phải hiểu)

## 1. Vì sao baseline gãy khi CNR giảm
Otsu chọn ngưỡng cực đại phương sai giữa hai lớp của histogram mức xám. Khi lỗi có độ chênh Δ nhỏ so với độ lệch chuẩn σ của nền (CNR = Δ/σ thấp), lớp "lỗi" chồng lấn gần như hoàn toàn lên phân bố nền ⇒ histogram không còn hai đỉnh, ngưỡng không tách được; thêm vào đó chiếu sáng không đều dịch mức xám nền theo vị trí nên một ngưỡng toàn cục không thể đúng ở mọi nơi.

## 2. Cơ chế của P (mỗi bước tác động lên đại lượng nào)
1. **Phẳng hóa nền** (Ch.2, lọc thông thấp): r = I − G_σb * I. Loại thành phần chiếu sáng biến thiên chậm; giữ lại nhiễu và lỗi (tần số cao hơn).
2. **Chuẩn hóa nhiễu cục bộ** (z-score): z = r / σ_loc. Đưa độ tương phản về đơn vị "số lần sigma nhiễu" ⇒ CNR trở thành đại lượng so sánh được giữa các vùng; ngưỡng không còn phụ thuộc mức nhiễu từng vùng. σ_loc ước lượng trên r đã cắt ngoại lai (±3·MAD) để lỗi không làm phình σ_loc.
3. **Làm mịn thang lỗi** (Ch.2, lọc Gaussian σ_s): trung bình hóa. Với nhiễu trắng, độ lệch chuẩn sau lọc giảm còn σ/(2√π σ_s) (vì Σk² = 1/(4πσ_s²)), trong khi đỉnh lỗi rộng w chỉ suy giảm hệ số A(w) = erf(w / (2√2 σ_s)). Lỗi nhỏ/mảnh bị đánh đổi: σ_s lớn tăng SNR nhưng làm mờ lỗi mảnh.
4. **Ngưỡng trễ hai mức** trên |z_s| đo bằng sigma bền vững (MAD): cùng ý tưởng hysteresis của Canny [Canny 1986] – điểm chắc chắn (≥ t_high) làm "hạt giống", điểm yếu (≥ t_low) chỉ được giữ nếu nối với hạt giống ⇒ lấp đầy lỗi mờ mà không kéo nhiễu rời rạc vào.
5. **Lọc thành phần liên thông nhỏ** (Ch.4, hình thái học): loại đốm nhiễu còn sót.

## 3. Dự đoán điểm gãy (viết TRƯỚC khi chạy E2–E4)
P phát hiện lỗi khi đỉnh lỗi sau làm mịn vượt ngưỡng: CNR · A ≥ t_high / G_eff ⇒
**CNR\* = t_high / (G_eff · A)**, với G_eff = hệ số giảm nhiễu thực đo trên nền tập dev (nhỏ hơn 2√π σ_s do nền thép có tương quan không gian), A = trung vị A(w) trên mask dev.
- Cận lý tưởng (nhiễu trắng): CNR\*_trắng = t_high / (2√π σ_s · A).
- Ở E4, CNR50 được ước lượng từ tám mức suy giảm có kiểm soát: tại mỗi mức, tính tỷ lệ ảnh eval có recall ≥ 0,5 rồi nội suy CNR tại tỷ lệ 50%. Đây là phép đo ở cấp ảnh, còn CNR* ở trên là xấp xỉ ngưỡng tín hiệu tại đỉnh lỗi; vì vậy so sánh hai giá trị là kiểm tra gần đúng, không phải đẳng thức lý thuyết.
- Dung sai tương đối ±35% là tiêu chí nhóm chọn trước để đánh giá mức gần đúng; phải báo cáo cả hai giá trị và sai lệch quan sát, kể cả khi dự đoán không đạt dung sai.
- Dự đoán này được tính bằng `scripts/predict_break_point.py` chỉ trên tập dev với tham số mặc định, ghi vào `docs/du_doan_diem_gay.json` kèm thời gian. **Phải commit trước khi chạy E2–E4.**
- Điểm yếu đã biết (để thảo luận): (i) G_eff phụ thuộc kết cấu nền; (ii) lỗi lớn hơn σ_b bị hấp thụ vào "nền" ở bước 1 (loại "patch" có nguy cơ nhất); (iii) CNR đo bằng std vành nền thô còn chứa biến thiên chiếu sáng, xấp xỉ σ_loc.

## 4. Vị trí trên thang tính mới
Mức 2 (ghép lọc thông thấp + z-score cục bộ + ngưỡng trễ để bù khuyết điểm của nhau, kèm lập luận cơ chế) và hướng tới Mức 3 (có suy dẫn định lượng CNR\* và kiểm chứng bằng E4). Nhóm phải ghi rõ trong báo cáo phần nào là của nhóm và phần nào lấy từ tài liệu (Otsu, Canny, giáo trình lọc ảnh).
