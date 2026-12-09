"""Thử quy tắc pose_dao_lr: 5 ca SAI phải ra đúng 5 cờ, 5 ca ĐÚNG phải ra 0 cờ."""
import csv
import sys
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "src"))
from quy_tac_ai import pose_dao_lr


def pose(**x):
    """Tạo dòng pose từ {số điểm: x}; thêm hậu tố _occ / _out trong tên để đặt trạng thái."""
    rows = []
    for k, v in x.items():
        pt = int(k.split("_")[0][1:])
        rows.append(dict(point=str(pt), x=str(v), y="100", occluded="1" if k.endswith("_occ") else "0",
                         outside="1" if k.endswith("_out") else "0"))
    return rows


def dong_that(lo, image_id, ann_id):
    with open(GOC / lo / "oms" / "pose_points.csv", newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["image_id"] == str(image_id) and r["person_ann_id"] == str(ann_id)]


class PoseDaoLR(unittest.TestCase):
    def test_5_ca_sai(self):
        ca = [
            ("vai đảo", pose(p6=300, p7=400, p12=300, p13=200)),
            ("hông đảo", pose(p6=400, p7=300, p12=200, p13=300)),
            ("vai đảo, cổ tay khoanh", pose(p6=300, p7=400, p10=350, p11=250)),
            ("hông đảo, vai chỉ thấy một bên", pose(p6=400, p12=200, p13=300)),
            ("dữ liệu thật CAB-L01 ảnh 10 ann 54 (vai và hông cùng đảo)", dong_that("luyen/CAB-L01", 10, 54)),
        ]
        ky_vong = [1, 1, 1, 1, 2]            # ca thật đảo cả vai lẫn hông nên ra 2 cờ
        tong = 0
        for (ten, rows), n in zip(ca, ky_vong):
            with self.subTest(ten):
                self.assertTrue(rows, "thiếu dữ liệu thử")
                cờ = pose_dao_lr(1, 1, rows)
                tong += len(cờ)
                self.assertEqual(len(cờ), n)
        self.assertEqual(tong, 6)

    def test_5_ca_dung(self):
        ca = [
            ("bình thường", pose(p6=400, p7=300, p12=380, p13=320)),
            ("khoanh tay: cổ tay bắt chéo", pose(p6=400, p7=300, p10=300, p11=400, p12=380, p13=320)),
            ("vai 6 bị che (occluded)", pose(p6_occ=100, p7=300, p12=380, p13=320)),
            ("điểm 7 ngoài khung (outside)", pose(p6=400, p7_out=500, p12=380, p13=320)),
            ("dữ liệu thật CAB-L01 ảnh 11 ann 63 (khoanh tay)", dong_that("luyen/CAB-L01", 11, 63)),
        ]
        for ten, rows in ca:
            with self.subTest(ten):
                self.assertTrue(rows, "thiếu dữ liệu thử")
                self.assertEqual(pose_dao_lr(1, 1, rows), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
