"""双肢格构柱计算逻辑的单元测试。

以课程讲义例题为基准：
双肢缀板柱，N = 400 kN，l0 = 2800 mm，16Mn，[σ] = 276 N/mm²，[λ] = 100，
热轧轻型槽钢，假设 λ = 70，λ1 = 30。
讲义结果：选用 [12，b = 150 mm，λx = 58.6，λey = 54.5，σ ≈ 210 N/mm²。
"""

import unittest

from app import sections
from app.calc import lattice
from app.sections import LIGHT


def example_input(**kwargs) -> lattice.LatticeInput:
    base = dict(
        column_type=lattice.OVAL,
        grade="16Mn",
        section_class="b",
        N=400.0,
        l0x=2800.0,
        l0y=2800.0,
        sigma_allow=276.0,
        lambda_allow=100.0,
        series=LIGHT,
        assumed_lambda=70.0,
        lambda1=30.0,
        area_ratio=5.5,
    )
    base.update(kwargs)
    return lattice.LatticeInput(**base)


class TestPhiCoefficient(unittest.TestCase):
    def test_table_values(self):
        self.assertAlmostEqual(lattice.phi_coefficient("16Mn", "b", 70)[0], 0.630)
        self.assertAlmostEqual(lattice.phi_coefficient("Q235", "b", 40)[0], 0.877)

    def test_interpolation(self):
        # 58.58 位于 50(0.775) 与 60(0.705) 之间
        phi, warn = lattice.phi_coefficient("16Mn", "b", 58.58)
        self.assertFalse(warn)
        self.assertAlmostEqual(phi, 0.775 - 0.0070 * 8.58, places=3)

    def test_bounds(self):
        self.assertAlmostEqual(lattice.phi_coefficient("Q235", "a", 10)[0], 0.900)
        phi, warn = lattice.phi_coefficient("16Mn", "b", 130)
        self.assertTrue(warn)
        self.assertAlmostEqual(phi, 0.330)


class TestSectionData(unittest.TestCase):
    def test_example_section(self):
        sec = sections.find_channel(LIGHT, "[12")
        self.assertAlmostEqual(sec.A, 13.28)
        self.assertAlmostEqual(sec.Ix, 303.9)
        self.assertAlmostEqual(sec.Iy, 31.2)
        self.assertAlmostEqual(sec.ix, 4.78)
        self.assertAlmostEqual(sec.z0, 1.54)

    def test_series_filter(self):
        self.assertEqual(len(sections.channels_for(sections.ORDINARY)), 30)
        self.assertEqual(len(sections.channels_for(sections.LIGHT)), 22)
        self.assertEqual(len(sections.channels_for(sections.ALL_SERIES)), 52)


class TestDesignExample(unittest.TestCase):
    def test_design_matches_textbook(self):
        res = lattice.design(example_input())
        self.assertTrue(res.ok)
        self.assertEqual(res.leg.series, LIGHT)
        self.assertEqual(res.leg.name, "[12")
        self.assertAlmostEqual(res.b, 150, delta=1)

        self.assertAlmostEqual(res.lambda_x, 58.6, delta=0.1)
        self.assertAlmostEqual(res.lambda_y, 45.5, delta=0.1)
        self.assertAlmostEqual(res.lambda_e, 54.5, delta=0.1)
        self.assertAlmostEqual(res.phi_x, 0.715, places=3)
        self.assertAlmostEqual(res.phi_y, 0.744, places=2)
        self.assertAlmostEqual(res.sigma_stability, 210, delta=1.5)
        self.assertAlmostEqual(res.sigma_strength, 150.6, delta=0.2)

    def test_laced_column_design(self):
        res = lattice.design(example_input(column_type=lattice.LACING, series="全部"))
        self.assertTrue(res.ok)
        # 缀条柱：λey² − λy² ≈ 27·A/A1
        self.assertAlmostEqual(res.lambda_e ** 2 - res.lambda_y ** 2,
                               27.0 * 5.5, delta=1e-6)

    def test_heavier_section_for_large_load(self):
        res = lattice.design(example_input(N=1200.0))
        self.assertTrue(res.ok)
        self.assertGreater(res.leg.area_mm2, 2000)

    def test_section_never_below_required_area(self):
        res = lattice.design(example_input())
        self.assertGreaterEqual(res.leg.area_mm2, res.A_leg_req - 1e-6)


class TestCheck(unittest.TestCase):
    def test_check_example(self):
        leg = sections.find_channel(LIGHT, "[12")
        res = lattice.check(example_input(), leg, 150)
        self.assertTrue(res.ok)
        self.assertAlmostEqual(res.Iy_total / 1e4, 1005.9, delta=1.0)
        self.assertAlmostEqual(res.iy, 61.5, delta=0.1)
        self.assertAlmostEqual(res.lambda_e, 54.5, delta=0.1)
        self.assertAlmostEqual(res.sigma_stability, 210, delta=1.5)

    def test_manual_spacing_change(self):
        leg = sections.find_channel(LIGHT, "[12")
        res = lattice.check(example_input(), leg, 200)
        self.assertTrue(res.ok)
        self.assertGreater(res.iy, 61.5)
        self.assertLess(res.lambda_e, 54.5)

    def test_spacing_too_small(self):
        leg = sections.find_channel(LIGHT, "[12")
        res = lattice.check(example_input(), leg, 80)
        self.assertFalse(res.ok)
        self.assertFalse(res.spacing_ok)
        self.assertIn("相碰", "".join(res.notes))

    def test_stiffness_failure(self):
        leg = sections.find_channel(LIGHT, "[5")
        res = lattice.check(example_input(N=100.0, l0x=6000.0, l0y=6000.0), leg, 200)
        self.assertFalse(res.ok)
        self.assertFalse(res.stiffness_ok)
        self.assertFalse(res.table_ok)

    def test_report_contains_steps(self):
        res = lattice.design(example_input())
        text = lattice.build_report(res)
        for key in ("肢件选型", "换算长细比", "强度", "刚度", "稳定", "结论"):
            self.assertIn(key, text)


if __name__ == "__main__":
    unittest.main()
