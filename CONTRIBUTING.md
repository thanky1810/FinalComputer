# Quy tắc Git (đọc trước khi làm)

1. **Không push thẳng lên `main`.** Mỗi người làm trên nhánh riêng:
   - `tv1-data`, `tv2-baseline`, `tv3-method`, `tv4-experiments`, `tv5-report`
2. Quy trình mỗi ngày:
   ```bash
   git checkout main && git pull
   git checkout tv?-xxx && git merge main     # lấy code mới nhất
   # ... làm việc ...
   git add <file của mình> && git commit -m "feat(baseline): thêm Canny baseline"
   git push origin tv?-xxx
   ```
3. Xong một phần → mở **Pull Request** vào `main`, nhờ 1 người khác review rồi mới merge.
4. **Chỉ sửa file trong thư mục mình sở hữu** (xem `docs/PHAN_CONG.md`). Cần sửa file của người khác → nhắn họ.
5. File dùng chung (`src/common/`) chỉ TV4 sửa; ai cần hàm mới thì nhờ TV4 thêm.
6. Không commit ảnh gốc nặng (>10MB) – để link tải trong `data/README_data.md`.
7. Commit message: `loại(phạm-vi): mô tả` – loại: feat, fix, docs, exp.
