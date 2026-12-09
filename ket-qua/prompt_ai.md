# Nhờ trợ lý AI viết một quy tắc kiểm — Day 23 · chặng 4

Quy tắc chọn: **`pose_dao_lr`** (Bài 4, OMS). Mã nguồn: [src/quy_tac_ai.py](../src/quy_tac_ai.py). Bài thử: [tests/test_quy_tac_ai.py](../tests/test_quy_tac_ai.py).
Trợ lý AI dùng: Claude (qua Claude Code). Chỉ gửi tên cột và vài dòng toạ độ giả lập, không gửi ảnh.

## Prompt đã dùng (4 phần)

1. **Dữ liệu vào**: `oms/pose_points.csv` với các cột `image_id, person_ann_id, point, x, y, occluded, outside, scope`. Mỗi person có tối đa 17 điểm đánh số 1–17. Toạ độ x tính bằng pixel, gốc ở góc trái ảnh. Hàm nhận `image_id`, `ann_id` và danh sách dòng CSV (dạng dict, giá trị là chuỗi) của MỘT person.
2. **Quy tắc** (chép từ guideline Day 22, Bài 4): L = bên trái ảnh = số lẻ, R = bên phải ảnh = số chẵn. Vai: điểm 7 (L) phải có x nhỏ hơn điểm 6 (R). Hông: điểm 13 (L) phải có x nhỏ hơn điểm 12 (R). Chỉ xét điểm Visible (`occluded=0` và `outside=0`). **Không kiểm cổ tay (10, 11)**, vì khoanh tay là hợp lệ. Nếu thiếu một trong hai điểm của cặp thì bỏ qua cặp đó.
3. **Kết quả ra**: trả về danh sách dict, mỗi cặp bị đảo là một cờ, với các cột `phan="oms"`, `doi_tuong=image_id`, `vi_tri="ann=<ann_id>"`, `quy_tac="pose_dao_lr"`, `muc="cao"`, `bai="Bài 4"`, `chi_tiet`.
4. **Ràng buộc**: chỉ thư viện chuẩn; dưới 15 dòng; không đọc ảnh/video.

## Kết quả thử

Chạy: `python -m unittest tests.test_quy_tac_ai -v` (kết quả: 2 bài thử OK, toàn bộ 10 bài thử của repo OK).

| Bộ thử | Số ca | Cờ mong đợi | Cờ thực tế |
|---|---|---|---|
| SAI cố ý | 5 | 6 (4 ca ra 1 cờ, ca dữ liệu thật ra 2 cờ) | **6** |
| ĐÚNG | 5 | 0 | **0** |

**5 ca sai:**
1. Vai đảo (x(7)=400 > x(6)=300), hông đúng: 1 cờ.
2. Hông đảo, vai đúng: 1 cờ.
3. Vai đảo kèm cổ tay khoanh tay: 1 cờ (cổ tay không bị tính).
4. Hông đảo, chỉ thấy một bên vai: 1 cờ (bên vai thiếu điểm bị bỏ qua).
5. Dữ liệu thật CAB-L01 ảnh 10 ann 54 (đáp án CAB-L01-023): vai và hông cùng đảo nên ra 2 cờ.

**5 ca đúng (0 cờ):**
1. Người bình thường.
2. Khoanh tay, cổ tay bắt chéo.
3. Vai 6 bị che (`occluded=1`).
4. Điểm 7 nằm ngoài khung (`outside=1`).
5. Dữ liệu thật CAB-L01 ảnh 11 ann 63 (đáp án CAB-L01-024, khoanh tay hợp lệ).

## Chỗ phải sửa

- Code AI viết ra chạy đúng ngay lần đầu. Chỗ phải sửa nằm ở **bài thử**: tôi đã kỳ vọng ca thật (ann 54) ra 1 cờ, nhưng nó đảo cả vai lẫn hông nên ra 2 cờ. Quy tắc đúng, kỳ vọng sai, nên đã sửa kỳ vọng thành 2 cờ và tổng thành 6.
- Quy tắc này dùng điều kiện `>=`, tức hai điểm trùng x cũng bị cờ. Điều này đúng ý guideline (L phải nằm hẳn bên trái), nhưng chưa có ca thử cho x trùng nhau.
- Quy tắc chưa kiểm cổ tay, đầu và khuỷu, nên không bắt được đảo ở các điểm đó.
- Script chính `src/kiem_cabin.py` (TODO-7) dùng cùng logic này. Báo cáo `ket-qua/report_CAB-B01.csv` do script chính sinh ra, không phải do `quy_tac_ai.py`.
