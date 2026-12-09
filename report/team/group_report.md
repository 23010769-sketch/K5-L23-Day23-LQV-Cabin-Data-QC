# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Lương Quốc Việt (TV1), bản nháp để cả nhóm rà soát   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 110 người, 15 ô ma trận | 29 | 29 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame / 11 sự kiện | 23 | 16 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 23 | 12 |
| **Tổng** | | **75** | **57** |

Mức còn lại: DMS 6 `tb` + 1 `thap`; OMS 6 `tb` + 5 `thap` (các quy tắc nâng cao, cố ý không đặt mức cao vì cần người mở ảnh).

Script: `src/kiem_cabin.py` (TODO-1 đến TODO-7 và cả bốn nhóm quy tắc tuỳ chọn), chạy trên lô CAB-B01 ra `ket-qua/report_CAB-B01.csv`. Quy tắc nhờ AI: `src/quy_tac_ai.py` (xem `ket-qua/prompt_ai.md`).

Kiểm trên lô luyện CAB-L01 (đối chiếu đáp án):
- Phần bắt buộc: recall 100% (26/26), precision 92,9% (26/28). Ngưỡng của lab là 80% và 70%.
- Phần tuỳ chọn: recall 100% (5/5), precision 50%. Cờ thừa của phần này là triệu chứng thật của lỗi đã biết (`lech_kich_ban`, `seat_theo_hong` ở ann=13) hoặc ca cần mở ảnh theo thiết kế (`ghe_tre_khong_tre`: ghế trống hay thiếu nhãn trẻ).

## 2. Người xem gì
- **OMS: đã mở 17 ảnh** (ảnh 3, 9, 10, 12, 15, 17, 18, 21, 23, 26, 28, 31, 33, 36, 37, 38, 39). Cả 12 cờ mức cao đều là lỗi thật. Ảnh lưu tại `ket-qua/issue/`.
- **DMS: đã mở biểu đồ/ảnh frame của 6 clip** (cab_1001, 1002, 1004, 1005, 1006, 1008) bằng `xem.py ear` và `xem.py dms`; chưa phát lại file video gốc. Thêm 1 cờ (cab_1003) đối chiếu `frames.csv` với `kich_ban.csv`.
- **Hồ sơ: đã đối chiếu 18 cờ** với `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `muc_tieu.json`. Không mở ảnh vì đây là tra cứu bảng.
- Tổng `issue_list.csv`: 46 dòng, gồm 39 lỗi thật và 7 ca hợp lệ đối chứng.
- Trong số đã mở: 39 lỗi thật, 7 hợp lệ, precision ước lượng = 39/46 ≈ 85%. Mẫu này thiên về cờ mức cao nên có thể lạc quan, và do một người nhận định, chưa được kiểm chéo.
- Ca hợp lệ đã xác nhận: ghế trẻ em trống ở 4 ảnh (ảnh 10, 18, 37, 39, khớp kịch bản OMS-02), cab_1006 ngẩng đầu nhìn trần (kịch bản DMS-06), belt=fastened ở ảnh 31 vì ảnh thấy dây, ghi chú "GPS tắt khi thu" ở cab_2019 (không có toạ độ).
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): **chưa thực hiện**, nên chưa ước lượng được tỉ lệ lỗi lọt.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **DMS mới mở 6/8 clip.** Chưa xem hình cho phần lớn cờ EAR, đảo trái-phải, Point ID trùng, Occluded + Outside và chồng sự kiện. Chưa mở clip cab_1007 (chỉ thấy cờ cấp clip và chồng sự kiện).
- **Lỗi script không thấy được:**
  - Mặt nạ dây lệch nhưng không cắt qua cổ tay (script chỉ kiểm cổ tay).
  - Tên hoặc biển số viết theo dạng chưa có trong mẫu regex (ví dụ tên không dấu gạch, biển số kiểu khác).
  - Ngáp/nhắm mắt nằm lọt giữa hai ngưỡng sự kiện.
- **Quy tắc còn báo nhầm hoặc gây nhiễu:**
  - `thieu_mat_na` ở ghế bị gán sai seat (ví dụ ảnh 38): lỗi gốc là nhãn ghế, không phải thiếu dây.
  - `ghe_tre_khong_tre` luôn cần người mở ảnh vì không phân biệt được ghế trống hợp lệ với thiếu nhãn trẻ: 4/5 cờ ở lô này là ghế trống hợp lệ.
  - `lech_kich_ban` và `seat_theo_hong` thường là triệu chứng thứ hai của một lỗi đã có cờ khác.
- **Ngưỡng EAR theo clip** dựa trên trung vị lúc mở mắt; clip có quá ít frame mở mắt sẽ có ngưỡng kém tin cậy. Ngưỡng MAR 0,6 chọn từ hai lô (ngáp ≈ 0,97, nói ≈ 0,3), chưa thử trên lô khác.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định (đề xuất): Hold.** Chưa release cho khách. Cần Rework hồ sơ và nhãn trước khi xem xét lại.
- **Lý do (dẫn mã issue):**
  - **Lộ danh tính (nghiêm trọng nhất):** tên thật trong tên file `Nguyen_Van_An_ngap.mp4` (I-030), `tran.thi.binh_dms03.mp4` (I-032); toạ độ trong ghi chú cab_2252 (I-031) và cab_2078 (I-033); biển số xe trong ghi chú cab_2276 (I-034). Dữ liệu cá nhân thật không được ra khỏi nhóm.
  - **Đồng ý:** phiếu C021 đã rút nhưng 5 clip vẫn trong manifest (I-013 là đại diện); phiếu C001 gán sai người (I-014); phiếu C045 do nhân viên tick (I-015); phiếu C026 thiếu tick `rut_lai` (I-016); một clip thật không có phiếu (I-017).
  - **Ô 1/Ô 3:** 3 ô ma trận thiếu clip thật (I-022 đến I-024); 3 synthetic trong tập test (I-019 đến I-021); P002 có clip ở cả train và test (I-018).
  - **OMS:** 12 lỗi thật mức cao (I-001 đến I-012: trùng ghế, trẻ ở ghế lái, thiếu thuộc tính, thiếu mặt nạ 3 ghế, mặt nạ phủ tay, pose đảo trái-phải, điểm occluded + outside, thiếu skeleton) cộng I-039, I-040, I-045.
  - **DMS:** 7 lỗi thật đã xem hình (I-025 đến I-029, I-036, I-038): phone đảo start/end, chớp mắt bị gán eyes_closed, yawn lệch khoảng 60 frame, gaze trống, thiếu skeleton longmayphai, nhãn miệng sai ở cab_1008, thiếu sự kiện nhắm mắt ở cab_1003.
- **Việc phải xong trước khi gửi khách:**
  1. Xoá tên thật, toạ độ và biển số khỏi tên file và ghi chú (I-030 đến I-034), đổi tên file theo mã người.
  2. Tạm giữ và xin lại phiếu cho clip của C021, C045, C026 và cab_2094.
  3. Chuyển 3 synthetic về train và chia lại P002 vào một tập.
  4. Thu thêm clip thật cho 3 ô ma trận thiếu.
  5. Sửa các lỗi OMS (seat, age, belt, mặt nạ, pose, nhãn trẻ) và các lỗi DMS đã xác nhận.
  6. Xem tiếp các cờ DMS chưa mở và một mẫu ngoài cờ để ước lượng lỗi lọt.
  7. Chạy lại `kiem_cabin.py` và so sánh số cờ với report hiện tại.
