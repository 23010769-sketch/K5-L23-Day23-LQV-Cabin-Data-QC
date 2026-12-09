# Báo cáo cá nhân · Day 23

- MSSV: 2A202603106
- Họ và tên: Trương Mỹ Tâm
- Tên nhóm: LQV

## Phần việc và bằng chứng

Phần việc: OMS (TV3) trong [src/kiem_cabin.py](../../src/kiem_cabin.py) và quy tắc nhờ AI, kiểm chéo cho Lương Quốc Việt.

- **TODO-6** (`todo6_bai2_mat_na`): thiếu mặt nạ dây chéo khi belt=fastened (`thieu_mat_na`), mặt nạ phủ cổ tay Visible (`mat_na_phu_tay`), hai mặt nạ trùng hơn 30% (`mat_na_trung`). Mặt nạ vẽ bằng `PIL.ImageDraw.polygon` rồi so pixel.
- **TODO-7** (`todo7_bai4_pose`): thiếu skeleton, Occluded + Outside, dưới 6 điểm Visible mà không ghi UNCERTAIN_SCOPE, đảo trái-phải ở vai và hông (không kiểm cổ tay). Mã `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`.
- **Quy tắc nhờ AI**: `pose_dao_lr` trong [src/quy_tac_ai.py](../../src/quy_tac_ai.py), bài thử 5 ca sai (6 cờ) và 5 ca đúng (0 cờ), ghi tại [ket-qua/prompt_ai.md](../../ket-qua/prompt_ai.md).
- Kết quả trên lô luyện CAB-L01: bắt đủ các lỗi OMS bắt buộc (CAB-L01-013, 017, 018, 021, 022, 023, 025), không cờ nhầm ở hai ca khoanh tay và ghế trẻ em hợp lệ.
- **Quy tắc tuỳ chọn OMS nâng cao** (`tuychon_oms_nang_cao`): `seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`. Trên lô luyện bắt đủ 3/3 lỗi OMS nâng cao (CAB-L01-014, 026, 028).
- Lô CAB-B01: 12 cờ OMS mức cao, đã mở cả 11 ảnh, ghi vào issue I-001 đến I-012 cùng ảnh trong `ket-qua/issue/`. Cờ nâng cao (11 cờ mức `tb`/`thap`) đã mở thêm 6 ảnh: 2 lỗi thật về ghế trẻ em (I-039, I-040), 1 belt không căn cứ (I-045) và 4 ghế trẻ em trống hợp lệ (I-041 đến I-044) cùng 1 belt hợp lệ (I-046).

## Điều rút ra

Cờ `thieu_mat_na` ở ảnh 38 (ann=246) cho thấy cờ chỉ là câu hỏi: người ghi seat=S4 nhưng hông và mặt nạ #247 nằm ở vùng S3. Lỗi thật là nhãn ghế, không phải thiếu dây, nên cách xử lý là sửa seat thành S3 chứ không vẽ thêm mặt nạ.

Phần còn có thể lọt hoặc cần xác nhận: ảnh 17 (ann=117) có vệt đen trên dây S2 nhưng dữ liệu không có mặt nạ diagonal cho S2, cần người phụ trách xác nhận trước khi vẽ. Ở phần OMS nâng cao, cờ `ghe_tre_khong_tre` không tự phân biệt được ghế trẻ em trống hợp lệ (4/5 cờ) với trường hợp thiếu nhãn trẻ thật sự (ảnh 36, I-040), nên luôn cần mở ảnh kiểm tay; tương tự, `belt_khong_can_cu` có thể báo nhầm khi người thiếu skeleton nhưng trên ảnh vẫn thấy mặt nạ dây (ảnh 31, I-046).
