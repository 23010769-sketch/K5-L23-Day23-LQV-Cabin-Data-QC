# Báo cáo cá nhân · Day 23

- MSSV: 2A202603157
- Họ và tên: Trần Thị Ngọc Ánh
- Tên nhóm: LQV

## Phần việc và bằng chứng

Phần việc: DMS và Bài 3 (TV2) trong [src/kiem_cabin.py](../../src/kiem_cabin.py), kiểm chéo cho Trương Mỹ Tâm.

- **TODO-3** (`todo3_dms_su_kien_vs_frame`): đối chiếu `events.csv` với nhãn frame. Mã quy tắc: `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan`.
- **TODO-4** (`todo4_dms_ear`): EAR theo ngưỡng từng clip (45% trung vị lúc eye=open, mỗi mắt riêng). Mã `ear_vs_nhan`.
- **TODO-5** (`todo5_bai3_cau_truc`): Point ID trùng, thiếu skeleton, Occluded + Outside, đảo trái-phải theo ảnh. Mã `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`.
- Kết quả trên lô luyện CAB-L01 (cả nhóm): recall bắt buộc 100% (26/26), precision 92,9% (26/28). Các lỗi DMS đều được bắt: CAB-L01-001, 003, 004, 006, 007, 008, 009, 010.
- **Quy tắc tuỳ chọn Bài 3 và MAR/kịch bản** (`tuychon_dms_mar_kich_ban`, `tuychon_bai3_vi_tri`): `mar_vs_nhan`, `lech_kich_ban`, `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc`. Trên lô luyện bắt đủ 2/2 lỗi vị trí Bài 3 (CAB-L01-002, 011).
- Lô CAB-B01: 23 cờ DMS trong `ket-qua/report_CAB-B01.csv` (16 mức cao). Đã mở biểu đồ/ảnh cho 6 clip. Năm cờ đầu đều là lỗi thật: I-025 (cab_1002, phone đảo start/end), I-026 (cab_1005, chớp mắt bị gán eyes_closed), I-027 (cab_1001, yawn lệch khoảng 60 frame), I-028 (cab_1004, gaze trống 300–304), I-029 (cab_1006, thiếu skeleton longmayphai 20–80). Thêm I-036 (cab_1008, MAR ≈ 1,0 nhưng mouth không phải yawn) là lỗi thật, và I-037 (cab_1006, thứ tự dọc mặt đảo khi ngẩng đầu) là ca hợp lệ đối chứng.

## Điều rút ra

Hai ca hợp lệ trong lô luyện dễ bị cờ nhầm nếu dùng quy tắc quá thô: cab_9002 đeo kính có EAR lúc mở chỉ khoảng 0,21 (CAB-L01-005) và cab_9004 đeo khẩu trang có môi Outside khi mouth=occluded (CAB-L01-012). Vì vậy EAR lấy ngưỡng theo trung vị của chính clip và cờ Occluded + Outside bỏ qua điểm môi khi mouth=occluded.

Phần còn có thể lọt: clip có quá ít frame eye=open khiến ngưỡng EAR kém tin cậy. Đã xem biểu đồ EAR/MAR cả 8 clip và ảnh frame cho các cờ cấu trúc Bài 3 (I-047 đến I-052 là lỗi thật), nhưng chưa phát lại video gốc; cần phát lại video cho các cờ mức `tb` (`nhay_diem`, `diem_ngoai_hop`) trước Day 24 để biết nhãn sai hay điểm Bài 3 sai.
