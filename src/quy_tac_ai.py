"""quy_tac_ai.py — quy tắc do trợ lý AI viết theo prompt trong ket-qua/prompt_ai.md.

Quy tắc: pose_dao_lr (Bài 4). Chỉ dùng thư viện chuẩn, không đọc ảnh/video.
"""

def pose_dao_lr(image_id, ann_id, rows):
    """rows: các dòng pose_points.csv của MỘT person. Trả list cờ; L = số lẻ = bên trái ảnh."""
    x = {int(r["point"]): float(r["x"]) for r in rows if r["occluded"] == "0" and r["outside"] == "0"}
    cờ = []
    for trai, phai in ((7, 6), (13, 12)):          # vai, hông. KHÔNG xét cổ tay: khoanh tay là hợp lệ
        if trai in x and phai in x and x[trai] >= x[phai]:
            cờ.append(dict(phan="oms", doi_tuong=str(image_id), vi_tri=f"ann={ann_id}", quy_tac="pose_dao_lr",
                           muc="cao", bai="Bài 4", chi_tiet=f"điểm {trai} nằm bên phải điểm {phai} trên ảnh"))
    return cờ
