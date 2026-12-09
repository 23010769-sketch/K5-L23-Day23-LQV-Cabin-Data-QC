"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics, sys
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

def da_bao(clip, a, b, quy_tac, le=3):
    """True nếu đã có cờ DMS cùng clip, mã nằm trong quy_tac, vị trí chồng a-b (nới le frame)."""
    for x in FLAGS:
        if x["phan"] == "dms" and x["doi_tuong"] == clip and x["quy_tac"] in quy_tac and x["vi_tri"]:
            s, t = (int(v) for v in x["vi_tri"].split("-"))
            if s <= b + le and a <= t + le:
                return True
    return False

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Bắt dạng Ho_Ten và GPS kèm số.
    Đã sửa: chữ 'GPS tắt' không có toạ độ thì không lộ vị trí, không phải cờ (ca hợp lệ CAB-L01-032)."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|(?:GPS|gps)\s*\d")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    THIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue                                   # synthetic không có người thật
        f, cid = r["file"], r["consent_id"]
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", "clip thật không có consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {p['person_id']}, clip là {r['person_id']}")
        thieu = [k for k in THIEU if p[k] != "1"]
        loi = []
        if p["trang_thai"] == "da_rut":
            loi.append(f"đã rút ngày {p['ngay_rut']}")
        if thieu:
            loi.append("thiếu tick " + ",".join(thieu))
        if p["nguoi_tick"] != "nguoi_tham_gia":
            loi.append(f"người tick là {p['nguoi_tick']}")
        if loi:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"phiếu {cid}: " + "; ".join(loi))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    split = L["chia_tap"]
    man = L["manifest"]
    for r in man:                                      # a) synthetic không nằm ở test
        if r["source"] == "synth" and split.get(r["file"]) == "test":
            flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3", "ảnh synthetic nằm trong tập test")
    tap_theo_nguoi = defaultdict(set)                  # b) một người không ở cả train và test
    for r in man:
        if r["file"] in split:
            tap_theo_nguoi[r["person_id"]].add(split[r["file"]])
    for p, taps in tap_theo_nguoi.items():
        if len(taps) > 1:
            flag("hoso", p, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{p} có clip ở {sorted(taps)}")
    # c) ma trận phủ: đếm clip THẬT theo (phụ kiện của người, ánh sáng)
    muc = L["muc_tieu"]
    dem = Counter()
    for r in man:
        if r["source"] == "real":
            dem[(L["nguoi"][r["person_id"]]["phu_kien"], r["light"])] += 1
    for hang in muc["hang"]:
        for cot in muc["cot"]:
            n = dem[(hang, cot)]
            if n < muc["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{hang}|{cot}", "o_thieu", "cao", "Ô 1",
                     f"{n} clip thật < mục tiêu {muc['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    for clip, frs in L["frames"].items():
        byf = {int(r["frame"]): r for r in frs}
        fr = sorted(byf)
        # chuẩn hoá: giá trị nhãn phải thuộc bảng mã
        for k, hop_le in GIA_TRI.items():
            sai = [f for f in fr if byf[f][k] not in hop_le]
            for a, b in gop_frame(sai):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{k} có giá trị ngoài bảng mã")
        # a) sự kiện đối chiếu với nhãn frame
        for e in L["events"].get(clip, []):
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in SU_KIEN:
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS", f"tên sự kiện {ten} lạ")
                continue
            if t < s:
                continue                               # đã báo ở dms_bang_su_kien
            trong = [f for f in range(s, t + 1) if f in byf]
            if ten == "eyes_closed":
                mo = [f for f in trong if byf[f]["eye"] == "open"]
                for a, b in gop_frame(mo):
                    if b == a:                         # một frame lẻ ở mép sự kiện là nhiễu nhãn
                        continue
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"eyes_closed {s}-{t} nhưng eye=open")
            else:
                col, val = ("mouth", "yawn") if ten == "yawn" else ("gaze", "phone")
                n = sum(byf[f][col] == val for f in trong)
                if n < (t - s + 1) / 2:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"{ten} {s}-{t} chỉ {n}/{t-s+1} frame có {col}={val}")
        # b) đoạn nhãn liên tục đủ dài mà không có sự kiện cùng loại phủ >= nửa đoạn
        for col, val, min_len, ten in (("eye", "closed", 16, "eyes_closed"),
                                       ("mouth", "yawn", 30, "yawn"),
                                       ("gaze", "phone", 30, "phone")):
            co = [byf[f][col] == val for f in fr]
            for i, j in runs(co):
                if j - i + 1 < min_len:
                    continue
                a, b = fr[i], fr[j]
                phu = set()
                for e in L["events"].get(clip, []):
                    if e["event"] == ten:              # start/end đảo vẫn tính là phủ đoạn đó
                        s_, t_ = sorted((int(e["start"]), int(e["end"])))
                        phu.update(range(s_, t_ + 1))
                if sum(f in phu for f in range(a, b + 1)) < (b - a + 1) / 2:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {b-a+1} frame, thiếu sự kiện {ten}")
        # c) hai sự kiện cùng loại chồng nhau
        theo_loai = defaultdict(list)
        for e in L["events"].get(clip, []):
            theo_loai[e["event"]].append((int(e["start"]), int(e["end"])))
        for ten, ds in theo_loai.items():
            ds.sort()
            for (s1, t1), (s2, t2) in zip(ds, ds[1:]):
                if s2 <= t1:
                    flag("dms", clip, f"{s1}-{max(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"{ten} {s1}-{t1} chồng {s2}-{t2}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frs in L["frames"].items():
        byf = {int(r["frame"]): r for r in frs}
        fr = sorted(byf)
        for mat in ("mattrai", "matphai"):
            ear = {f: ear_mat(diem_dung_duoc(L, clip, f), mat) for f in fr}
            mo = [ear[f] for f in fr if byf[f]["eye"] == "open" and ear[f] is not None]
            if not mo:
                continue
            nguong = 0.45 * statistics.median(mo)      # ngưỡng riêng của clip này
            sai = [f for f in fr if byf[f]["eye"] == "open" and ear[f] is not None and ear[f] < nguong]
            for a, b in gop_frame(sai):
                if b - a + 1 >= 5:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                         f"{mat}: eye=open nhưng EAR < {nguong:.3f} (45% mức mở của clip)")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    for clip, frs in L["frames"].items():
        mouth = {int(r["frame"]): r["mouth"] for r in frs}
        trung, thieu, occ_out, dao = [], [], [], []
        for f in sorted(mouth):
            pts = L["diem"].get((clip, f), [])
            if not pts or set(SKELETON) - {p["skeleton"] for p in pts}:
                thieu.append(f)
            if len({(p["group"], p["point_id"]) for p in pts}) < len(pts):
                trung.append(f)
            for p in pts:
                if p["occluded"] == "1" and p["outside"] == "1":
                    # khẩu trang: môi Outside khi mouth=occluded là hợp lệ
                    mieng = p["skeleton"] in ("moingoai", "moitrong") and mouth[f] == "occluded"
                    if not mieng:
                        occ_out.append(f)
                        break
            d = diem_dung_duoc(L, clip, f)
            def tb(ids, can):
                v = [d[i][0] for i in ids if i in d]
                return sum(v) / len(v) if len(v) >= can else None
            mt_trai, mt_phai = tb(range(14, 22), 4), tb(range(22, 30), 4)
            lm_trai, lm_phai = tb(range(0, 5), 3), tb(range(5, 10), 3)
            if (mt_trai is not None and mt_phai is not None and mt_trai >= mt_phai) or \
               (lm_trai is not None and lm_phai is not None and lm_trai >= lm_phai):
                dao.append(f)
        for ds, rule, chi in ((trung, "trung_point_id", "Point ID trùng trong group"),
                              (thieu, "thieu_skeleton", "skeleton không có điểm nào"),
                              (occ_out, "occ_va_out", "điểm vừa Occluded vừa Outside"),
                              (dao, "dao_trai_phai", "mắt/lông mày đảo trái-phải theo ảnh")):
            for a, b in gop_frame(ds):
                flag("dms", clip, f"{a}-{b}", rule, "cao", "Bài 3", chi)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw
    ten = L["ten_lop"]
    kich = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def raster(seg, w, h):
        im = Image.new("L", (w, h), 0)
        dr = ImageDraw.Draw(im)
        for poly in seg:
            dr.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1)
        return np.array(im, dtype=bool)

    for img, anns in L["anh"].items():
        w, h = kich[img]
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        masks = {}                                     # id -> (ann, ảnh nhị phân)
        for m in anns:
            if ten[m["category_id"]] == "seatbelt" and m.get("attributes", {}).get("part") == "diagonal":
                masks[m["id"]] = (m, raster(m["segmentation"], w, h))
        for p in nguoi:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") != "fastened" or not seat:
                continue
            cung_ghe = [mid for mid, (m, _) in masks.items() if m["attributes"]["seat"] == seat]
            if not cung_ghe:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{seat} belt=fastened nhưng không có mặt nạ dây chéo")
            pose = L["pose"].get(p["id"], {})
            for mid in cung_ghe:                       # cổ tay nhìn thấy nằm trong mặt nạ
                arr = masks[mid][1]
                for pt in (10, 11):
                    r = pose.get(pt)
                    if r and r["occluded"] == "0" and r["outside"] == "0":
                        x, y = round(float(r["x"])), round(float(r["y"]))
                        if 0 <= x < w and 0 <= y < h and arr[y, x]:
                            flag("oms", img, f"ann={mid};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                                 f"{seat}: cổ tay {pt} nằm trong mặt nạ dây chéo")
                            break
        ids = list(masks)                              # hai mặt nạ trùng > 30% mặt nạ nhỏ hơn
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                A, B = masks[ids[i]][1], masks[ids[j]][1]
                inter, nho = np.logical_and(A, B).sum(), min(A.sum(), B.sum())
                if nho and inter > 0.3 * nho:
                    flag("oms", img, f"ann={ids[i]};{ids[j]}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ trùng {inter / nho:.0%}")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for p in L["coco"]["annotations"]:
        if ten[p["category_id"]] != "person":
            continue
        img, pid = p["image_id"], p["id"]
        pose = L["pose"].get(pid)
        if not pose:
            flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4", "person không có skeleton")
            continue
        ngoai = [pt for pt, r in pose.items() if r["occluded"] == "1" and r["outside"] == "1"]
        if ngoai:
            flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4", f"điểm {ngoai} vừa Occluded vừa Outside")
        vis = {pt for pt, r in pose.items() if r["occluded"] == "0" and r["outside"] == "0"}
        if len(vis) < NGUONG_POSE_VISIBLE and not any(r["scope"] == "UNCERTAIN_SCOPE" for r in pose.values()):
            flag("oms", img, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4",
                 f"chỉ {len(vis)}/17 điểm Visible, không ghi UNCERTAIN_SCOPE")
        def x(pt):
            return float(pose[pt]["x"]) if pt in vis else None
        for trai, phai in ((7, 6), (13, 12)):          # L = số lẻ = bên trái ảnh
            if x(trai) is not None and x(phai) is not None and x(trai) >= x(phai):
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     f"điểm {trai} nằm bên phải điểm {phai} trên ảnh")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ten = re.compile(r"[a-z]{2,}(?:\.[a-z]{2,}){1,3}_")                 # tran.thi.binh_
    toa_do = re.compile(r"\b\d{1,3}\.\d{3,}\s*,\s*\d{1,3}\.\d{3,}\b")  # 21.0131, 105.7768
    co_gps = re.compile(r"GPS|gps")                                      # đã có cờ cơ bản nếu có chữ GPS + số
    bien_so = re.compile(r"\b\d{2}[A-Z]{1,2}-\d{3}\.\d{2}\b")             # 30A-512.34
    for r in L["manifest"]:
        f, gc = r["file"], r["ghi_chu"]
        if ten.search(f):
            flag("hoso", f, "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2", "tên người viết thường dạng ho.ten_")
        if toa_do.search(gc) and not co_gps.search(gc):
            flag("hoso", f, "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2", "toạ độ không kèm chữ GPS")
        if bien_so.search(f + " " + gc):
            flag("hoso", f, "file+ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2", "biển số xe trong tên file/ghi chú")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    NGUONG_MAR = 0.6                                   # ngáp ~0,97; nói chuyện tối đa ~0,3 (đo trên hai lô)
    for clip, frs in L["frames"].items():
        byf = {int(r["frame"]): r for r in frs}
        fr = sorted(byf)
        cao = []
        for f in fr:
            m = mar(diem_dung_duoc(L, clip, f))
            cao.append(m is not None and m >= NGUONG_MAR and byf[f]["mouth"] not in ("yawn", "occluded"))
        for i, j in runs(cao):
            a, b = fr[i], fr[j]
            if j - i + 1 >= 10 and not da_bao(clip, a, b, ("su_kien_vs_frame", "frame_thieu_su_kien")):
                flag("dms", clip, f"{a}-{b}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                     f"MAR >= {NGUONG_MAR} liên tục {j-i+1} frame nhưng mouth={byf[a]['mouth']}")
    kich_ban_cua = {r["file"][:-4]: r["scenario"] for r in L["manifest"] if r["file"].endswith(".mp4")}
    for clip in L["frames"]:
        kb = L["kich_ban"].get(kich_ban_cua.get(clip, ""))
        if not kb:
            continue
        ky_vong = Counter()
        for kv in kb["su_kien_ky_vong"].split(";"):
            if "=" in kv:
                ten, n = kv.split("=")
                ky_vong[ten.strip()] = int(n)
        co = Counter(e["event"] for e in L["events"].get(clip, []))
        if any(ky_vong[t] != co[t] for t in SU_KIEN):
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                 f"{kb['scenario']} kỳ vọng {dict(ky_vong) or '-'}, đã gán {dict(co) or '-'}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        for p in nguoi:
            at, pose = p.get("attributes", {}), L["pose"].get(p["id"], {})
            vis = {pt for pt, r in pose.items() if r["occluded"] == "0" and r["outside"] == "0"}
            if at.get("belt") == "fastened" and not ({6, 7} & vis):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng hai vai không Visible (nên là unknown?)")
            hong = [pose[k] for k in (12, 13) if k in pose and pose[k]["outside"] == "0"]
            if len(hong) == 2 and at.get("seat"):
                hx = sum(float(r["x"]) for r in hong) / 2
                hy = sum(float(r["y"]) for r in hong) / 2
                trong = [s for s, (x1, y1, x2, y2) in L["vung_ghe"].items() if x1 <= hx <= x2 and y1 <= hy <= y2]
                if len(trong) == 1 and trong[0] != at["seat"]:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"seat={at['seat']} nhưng trung điểm hông nằm ở {trong[0]}")
        for cs in ghe_tre:
            x, y, w, h = cs["bbox"]
            ghe = cs.get("attributes", {}).get("seat")
            co_tre = False
            for p in nguoi:
                px, py, pw, ph = p["bbox"]
                if x <= px + pw / 2 <= x + w and y <= py + ph / 2 <= y + h:
                    co_tre = True
                    if p.get("attributes", {}).get("seat") != ghe:
                        flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                             f"person nằm trong child_seat {ghe} nhưng seat={p.get('attributes', {}).get('seat')}")
                elif p.get("attributes", {}).get("seat") == ghe and p.get("attributes", {}).get("age") == "child":
                    co_tre = True
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat {ghe} không có person: ghế trống hay thiếu nhãn trẻ? (mở ảnh)")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    TRUNG_LAP = ("dao_trai_phai", "trung_point_id", "thieu_skeleton", "occ_va_out", "diem_ngoai_hop")
    for clip, frs in L["frames"].items():
        byf = {int(r["frame"]): r for r in frs}
        fr = sorted(byf)
        ngoai, nhay, doc = [], [], []
        truoc = {}
        for f in fr:
            r = byf[f]
            try:
                x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            except ValueError:
                truoc = {}
                continue
            cx, cy, rong = (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1
            nhom, y_tb = defaultdict(list), defaultdict(list)
            for p in L["diem"].get((clip, f), []):
                if p["x"] == "" or p["outside"] == "1":
                    continue
                x, y = float(p["x"]), float(p["y"])
                if not (x1 <= x <= x2 and y1 <= y <= y2):
                    ngoai.append(f)
                nhom[p["skeleton"]].append((x - cx, y - cy))
                y_tb[p["skeleton"]].append(y)
            tam = {s: (sum(v[0] for v in vs) / len(vs), sum(v[1] for v in vs) / len(vs)) for s, vs in nhom.items()}
            if any(s in truoc and math.hypot(v[0] - truoc[s][0], v[1] - truoc[s][1]) > 0.1 * rong
                   for s, v in tam.items()):
                nhay.append(f)
            truoc = tam
            mat = y_tb["mattrai"] + y_tb["matphai"]
            if mat and y_tb["songmui"] and y_tb["moingoai"]:
                m_mat, m_mui, m_moi = (sum(v) / len(v) for v in (mat, y_tb["songmui"], y_tb["moingoai"]))
                if not (m_mat < m_mui < m_moi):
                    doc.append(f)
        for a, b in gop_frame(ngoai):
            flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Bài 3", "điểm Visible nằm ngoài hộp mặt")
        for a, b in gop_frame(nhay):
            if not da_bao(clip, a - 1, b, TRUNG_LAP):
                flag("dms", clip, f"{a}-{b}", "nhay_diem", "tb", "Bài 3", "skeleton nhảy > 10% bề rộng mặt giữa hai frame")
        for a, b in gop_frame(doc):
            if b - a + 1 >= 5:
                flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3",
                     "thứ tự dọc mắt < mũi < miệng bị phá (mặt ngửa với camera táp-lô là hợp lệ)")

# =====================================================================
def main():
    # PowerShell trên Windows có thể dùng cp1252, không in được thông báo tiếng Việt.
    # Cấu hình UTF-8 để lệnh QC hoàn tất thay vì lỗi ở dòng tổng kết cuối.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
