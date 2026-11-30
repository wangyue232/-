"""受弯构件正截面计算逻辑的单元测试。"""

import unittest

from app.calc import flexure


class TestFlexureDesign(unittest.TestCase):
    def test_basic_design(self):
        """C30 + HRB400 常规截面配筋，验证手算结果。"""
        res = flexure.design("C30", "HRB400", b=250, h=500, as_=40, M=100)
        self.assertTrue(res.ok)
        self.assertAlmostEqual(res.h0, 460, places=1)
        self.assertAlmostEqual(res.xi, 0.142, places=2)
        self.assertAlmostEqual(res.As, 650, delta=5)
        self.assertAlmostEqual(res.rho_min, 0.002, places=4)

    def test_over_reinforced(self):
        """ξ 超过界限 → 超筋，ok 应为 False。"""
        res = flexure.design("C30", "HRB400", b=200, h=300, as_=35, M=90)
        self.assertFalse(res.ok)
        self.assertIn("超筋", "".join(res.notes))

    def test_extremely_insufficient(self):
        """αs ≥ 0.5 的严重不足截面 → ok 应为 False。"""
        res = flexure.design("C30", "HRB400", b=100, h=200, as_=35, M=300)
        self.assertFalse(res.ok)
        self.assertIn("截面尺寸严重不足", "".join(res.notes))

    def test_min_reinforcement(self):
        """小弯矩下计算配筋小于最小配筋 → 取 As,min。"""
        res = flexure.design("C30", "HRB400", b=250, h=500, as_=40, M=15)
        self.assertTrue(res.ok)
        self.assertAlmostEqual(res.As, res.As_min, delta=0.5)

    def test_negative_moment(self):
        res = flexure.design("C30", "HRB400", b=250, h=500, as_=40, M=0)
        self.assertFalse(res.ok)


class TestFlexureCheck(unittest.TestCase):
    def test_roundtrip(self):
        """配筋后验算承载力应回推到原弯矩。"""
        res_d = flexure.design("C30", "HRB400", b=250, h=500, as_=40, M=100)
        res_c = flexure.check("C30", "HRB400", b=250, h=500, as_=40, As=res_d.As)
        self.assertTrue(res_c.ok)
        self.assertAlmostEqual(res_c.Mu, 100, delta=1)

    def test_under_reinforced(self):
        """配筋过少 → 少筋，ok 应为 False。"""
        res = flexure.check("C30", "HRB400", b=250, h=500, as_=40, As=100)
        self.assertFalse(res.ok)
        self.assertIn("最小配筋", "".join(res.notes))


if __name__ == "__main__":
    unittest.main()
