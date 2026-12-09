# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Lương Quốc Việt (TV1), bản nháp để cả nhóm rà soát   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest 354 dòng, phiếu 56, người 110, chia tập, ma trận 15 ô) | 354 dòng manifest | 27 | 27 |
| DMS (8 clip × 360 frame, 11 sự kiện, 50 điểm Bài 3) | 8 clip / 2880 frame | 16 | 16 |
| OMS (Bài 1, 2, 4; 40 ảnh, 264 nhãn) | 40 ảnh / 264 nhãn | 12 | 12 |
| **Tổng** | | **55** | **55** |

Script: `src/kiem_cabin.py` (đã hoàn thành TODO-1 đến TODO-7), chạy trên lô CAB-B01 ra `ket-qua/report_CAB-B01.csv`.

Kiểm trên lô luyện CAB-L01 (đối chiếu đáp án): recall bắt buộc 100% (26/26), precision bắt buộc 89,7% (26/29). Hai cờ nhầm còn lại thuộc nhóm mặt nạ S4 và nhãn GPS tắt của checker có sẵn (xem mục 3).

## 2. Người xem gì
- **Đã mở ảnh OMS: 11/11 ảnh có cờ OMS** (ảnh 3, 9, 12, 17, 21, 23, 26, 28, 31, 33, 38, lưu tại `ket-qua/issue/`). Cả 12 cờ OMS mức cao đều được ghi là lỗi thật, kèm bằng chứng trong `ket-qua/issue_list.csv`.
- **Đã đối chiếu dữ liệu: 12 cờ hồ sơ** với `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `muc_tieu.json`. Không mở ảnh vì đây là tra cứu bảng.
- **Đã mở ảnh/biểu đồ DMS: 5 cờ** (cab_1001, 1002, 1004, 1005, 1006) bằng `xem.py ear` và `xem.py dms`. Cả 5 là lỗi thật. Chưa phát lại file video gốc.
- Mẫu kiểm tay ngoài cờ: **chưa thực hiện**. Cần mở thêm ảnh OMS không có cờ và một số clip DMS để ước lượng lỗi lọt.
- Trong số đã mở: 17 lỗi thật (12 OMS + 5 DMS), 0 hợp lệ, precision ước lượng 100%. Con số này lạc quan vì chỉ mở các cờ cao và do một người nhận định, chưa được kiểm chéo. 12 cờ hồ sơ được tra bảng CSV.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **DMS mới mở 5/16 cờ.** 11 cờ còn lại (EAR, đảo trái-phải, Point ID trùng, Occluded + Outside, chồng sự kiện, nhắm mắt thiếu sự kiện) chưa được xem hình.
- **Lỗi script không thấy được:**
  - Mặt nạ dây lệch nhưng không cắt qua cổ tay (script chỉ kiểm cổ tay).
  - Trẻ ở ghế trẻ em mà không có nhãn person (mục tuỳ chọn, chưa làm).
  - Ghế theo hông, belt=fastened khi bị che, MAR và số sự kiện theo kịch bản (mục tuỳ chọn, chưa làm).
  - Ngáp/nhắm mắt nằm lọt giữa hai ngưỡng sự kiện.
- **Quy tắc còn báo sai:**
  - Mặt nạ thiếu của S4 (ann=19, ann=73 trong lô luyện): đây là hệ quả của nhãn ghế hoặc belt sai, không phải thiếu dây. Cần sửa nhãn gốc trước.
  - Checker có sẵn báo "GPS tắt" là cờ nhầm (CAB-L01-032). Cần thêm điều kiện ở mục tuỳ chọn.
  - Ô 2/Ô 3: script chưa biết ngữ cảnh ngoài manifest, ví dụ phiếu gửi sau.
- **Ngưỡng EAR theo clip** dựa trên trung vị lúc mở mắt. Clip có quá ít frame mở mắt sẽ có ngưỡng kém tin cậy.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định (đề xuất): Hold.** Chưa release. Cần Rework phần hồ sơ trước khi xem xét lại.
- **Lý do (dẫn mã issue):**
  - Hồ sơ: phiếu C021 đã rút nhưng 5 clip vẫn còn trong manifest (I-013 là đại diện; đủ 5 clip trong report). Phiếu sai người C001 (I-014). Phiếu C045 do nhân viên tick (I-015) và phiếu C026 thiếu tick rut_lai (I-016), mỗi phiếu có nhiều clip liên quan. Một clip thật thiếu phiếu (I-017). Ô 1 thiếu 3 ô ma trận (I-022 đến I-024). Ô 3 có 3 synthetic trong test (I-019 đến I-021) và P002 ở cả hai tập (I-018).
  - OMS: 12 lỗi thật ở mức cao, gồm trùng ghế, trẻ ở ghế lái, thiếu thuộc tính, thiếu mặt nạ 3 ghế, mặt nạ phủ tay, pose đảo trái-phải, điểm occluded + outside, thiếu skeleton (I-001 đến I-012).
  - DMS: 5 lỗi thật đã xem hình (I-025 đến I-029): phone đảo start/end, chớp mắt bị gán eyes_closed, yawn lệch khoảng 60 frame, gaze trống, thiếu skeleton longmayphai.
- **Việc phải xong trước khi gửi khách:**
  1. Tạm giữ các clip của C021, C045, C026 và cab_2094, xin lại phiếu đúng người.
  2. Chuyển 3 synthetic về train và chia lại P002 vào một tập.
  3. Thu thêm clip thật cho 3 ô ma trận thiếu.
  4. Sửa 12 lỗi OMS mức cao (seat, age, belt, mặt nạ, pose).
  5. Sửa 5 lỗi DMS trong `events.csv`, `frames.csv`, `face_points.csv`; xem tiếp 11 cờ DMS còn lại.
  6. Chạy lại `kiem_cabin.py` và so sánh số cờ với report hiện tại.
