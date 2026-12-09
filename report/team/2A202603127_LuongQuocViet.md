# Báo cáo cá nhân · Day 23

- MSSV: 2A202603127
- Họ và tên: Lương Quốc Việt
- Tên nhóm: LQV

## Phần việc và bằng chứng

Phần việc: hồ sơ (TV1), setup và tích hợp script, tổng hợp Ô 4, kiểm chéo cho Trần Thị Ngọc Ánh.

- **TODO-1** (`todo1_hoso_phieu`): chỉ clip `real` cần phiếu; kiểm phiếu không tồn tại, sai người, đã rút, thiếu tick, người tick không phải người tham gia. Mã `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`. Đã bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()` vì nó cờ cả 21 dòng synthetic hợp lệ (CAB-L01-039).
- **TODO-2** (`todo2_hoso_chia_tap_ma_tran`): synthetic trong test, một người ở cả train và test, ô ma trận thiếu clip thật. Mã `synth_trong_test`, `ro_ri_nguoi`, `o_thieu`.
- **Danh tính nâng cao** (`tuychon_danh_tinh_nang_cao`): tên viết thường `ho.ten_`, toạ độ không có chữ GPS, biển số xe; và sửa checker cơ bản để "GPS tắt" không còn là cờ.
- Kết quả trên lô luyện CAB-L01: recall bắt buộc 100% (26/26), precision 92,9%. Toàn bộ 10 bài thử của repo chạy OK.
- Lô CAB-B01: `ket-qua/report_CAB-B01.csv` có 75 cờ; 29 cờ hồ sơ. Đối chiếu 18 cờ hồ sơ với CSV, ghi vào issue I-013 đến I-024 và I-030 đến I-035. Ô 4 tại `report/team/group_report.md`, quyết định đề xuất Hold, dẫn I-030 đến I-034 (lộ danh tính), I-013 đến I-017 (phiếu), I-018 đến I-024 (chia tập, ma trận).

## Điều rút ra

Ca "GPS tắt khi thu" ở cab_2019 cho thấy cờ chỉ là câu hỏi: checker cơ bản báo nhầm vì chỉ tìm chữ GPS, trong khi ghi chú không có toạ độ nên không lộ vị trí (CAB-L01-032 là ca hợp lệ tương tự). Cách xử lý là bắt GPS kèm số, và đối chứng bằng ca hợp lệ này. Ngược lại, cờ cơ bản bỏ sót tên `tran.thi.binh_dms03.mp4`, toạ độ không có chữ GPS ở cab_2078 và biển số ở cab_2276, nên cần các quy tắc nâng cao.

Phần còn có thể lọt: tên, toạ độ hoặc biển số theo dạng chưa nằm trong mẫu regex (ví dụ tên không có dấu gạch, biển số kiểu khác). Mẫu kiểm tay ngoài cờ đã làm: 278 dòng manifest thật không bị cờ được kiểm độc lập 6 loại nhất quán và không thấy lỗi lọt, nhưng 5 ảnh OMS ngẫu nhiên là mẫu nhỏ nên ước lượng lỗi lọt chưa chắc. Ngoài ra 74% dòng có điều kiện ánh sáng lệch so với kịch bản ở cả hai lô nên cần hỏi team thu xem đó là đặc điểm dữ liệu hay lỗi.
