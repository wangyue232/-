"""双肢格构式轴心受压柱设计（缀条柱 / 缀板柱）。

计算方法与公式取自课程讲义《结构设计原理》第九讲“格构式轴心受压杆的设计”，
采用容许应力法。

主要步骤
--------
1. 确定肢件型号（按实轴稳定要求）：
   假设长细比 λ → 查 φ1 表 → A ≥ N/(φ1[σ])，ix ≥ l0x/λ → 选槽钢型号。
2. 确定肢件间距（按等稳定原则 λey = λx）：
   缀板柱  λy = √(λx² − λ1²)
   缀条柱  λy = √(λx² − 27A/A1)
   iy = l0y/λy，b = iy/α2（双肢槽钢 α2 = 0.38）。
3. 强度、刚度、整体稳定验算：
   强度  σ = N/An ≤ [σ]
   刚度  λmax = max(λx, λey) ≤ [λ]
   稳定  σ = N/(φ1A) ≤ [σ]，φ1 = min(φ1x, φ1y)

单位：N 用 kN，长度用 mm，应力用 N/mm²。
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from app import data
from app.sections import ChannelSection, channels_for

# 双肢槽钢绕虚轴的回转半径与肢件间距的经验关系：i_y = α2 · b（讲义图 4-18）
ALPHA2 = 0.38
# 缀条柱换算长细比系数：λey = √(λy² + 27A/A1)
LACING_COEFF = 27.0

OVAL = "缀板柱"
LACING = "缀条柱"


# ---------------------------------------------------------------------------
# 稳定系数
# ---------------------------------------------------------------------------
def phi_coefficient(grade: str, section_class: str, lam: float) -> tuple[float, bool]:
    """查稳定系数 φ1，返回 (φ1, 是否超出表格范围)。

    表格覆盖 λ = 30~120，λ < 30 取表格下限值，λ > 120 取上限值并给出标志。
    λ 不为整数时按线性插值（讲义要求）。
    """
    table = data.PHI_STABILITY[section_class]
    lams = sorted(table)

    if lam <= lams[0]:
        return table[lams[0]][grade], False
    if lam >= lams[-1]:
        return table[lams[-1]][grade], lam > lams[-1]

    for lo, hi in zip(lams, lams[1:]):
        if lo <= lam <= hi:
            v_lo = table[lo][grade]
            v_hi = table[hi][grade]
            return v_lo + (v_hi - v_lo) * (lam - lo) / (hi - lo), False
    return table[lams[-1]][grade], True


# ---------------------------------------------------------------------------
# 输入 / 输出
# ---------------------------------------------------------------------------
@dataclass
class LatticeInput:
    """双肢格构柱的设计条件。"""

    column_type: str = OVAL
    grade: str = "16Mn"
    section_class: str = "b"
    N: float = 400.0             # 轴心压力 kN
    l0x: float = 2800.0          # 对实轴计算长度 mm
    l0y: float = 2800.0          # 对虚轴计算长度 mm
    sigma_allow: float = 276.0   # 容许应力 [σ] N/mm²
    lambda_allow: float = 100.0  # 容许长细比 [λ]
    series: str = "全部"          # 槽钢系列
    assumed_lambda: float = 70.0  # 假设长细比（自动设计）
    lambda1: float = 30.0        # 缀板柱分肢长细比 λ1
    area_ratio: float = 5.5      # 缀条柱 A/A1


@dataclass
class LatticeResult:
    """双肢格构柱计算结果（设计与验算共用）。"""

    mode: str                    # "design" / "check"
    inp: LatticeInput
    leg: ChannelSection
    b: float                     # 肢件间距 mm

    # 选型过程（自动设计）
    phi_assumed: float = 0.0
    A_req: float = 0.0           # 所需总截面积 mm²
    A_leg_req: float = 0.0       # 单肢所需面积 mm²
    ix_req: float = 0.0          # 所需回转半径 mm
    iy_req: float = 0.0
    lam_y_req: float = 0.0
    b_prelim: float = 0.0
    b_governed_by_min: bool = False

    # 截面几何
    A_total: float = 0.0         # 2A mm²
    Iy_total: float = 0.0        # 绕虚轴惯性矩 mm⁴
    iy: float = 0.0              # 绕虚轴回转半径 mm

    # 长细比与稳定系数
    lambda_x: float = 0.0
    lambda_y: float = 0.0
    lambda_e: float = 0.0        # 换算长细比
    phi_x: float = 0.0
    phi_y: float = 0.0
    phi_min: float = 0.0

    # 验算
    sigma_strength: float = 0.0
    sigma_x: float = 0.0          # 对实轴的稳定应力
    sigma_stability: float = 0.0
    strength_ok: bool = False
    stiffness_ok: bool = False
    stability_ok: bool = False
    spacing_ok: bool = True
    table_ok: bool = True
    ok: bool = False
    utilization: float = 0.0     # 利用率（用于多方案比较）

    notes: list[str] = field(default_factory=list)
    trials: list[str] = field(default_factory=list)


@dataclass
class _Geometry:
    A: float
    Iy: float
    iy: float


def _geometry(leg: ChannelSection, b: float) -> _Geometry:
    """双肢组合截面几何特性（mm 制）。

    两槽钢腹板朝外、翼缘相对；b 为两腹板外缘之间的距离，z0 为形心至腹板外缘距离。
    绕实轴的回转半径与单根槽钢相同，直接用型钢表的 ix。
    """
    A = 2.0 * leg.area_mm2
    lever = b / 2.0 - leg.z0 * 10.0
    Iy = 2.0 * (leg.Iy * 1e4 + leg.area_mm2 * lever ** 2)
    iy = math.sqrt(Iy / A)
    return _Geometry(A, Iy, iy)


def _converted_slenderness(lam_y: float, inp: LatticeInput) -> float:
    """换算长细比 λey。"""
    if inp.column_type == LACING:
        return math.hypot(lam_y, math.sqrt(LACING_COEFF * inp.area_ratio))
    return math.hypot(lam_y, inp.lambda1)


def _spacing_for(leg: ChannelSection, inp: LatticeInput) -> tuple[float, float, float, bool]:
    """按等稳定原则确定肢件间距。

    返回 (b, λy 目标值, 计算间距, 是否由构造最小间距控制)。
    计算得到的 λy 无实数解（λx 过小）时，按构造最小间距 2·bf 取整。
    """
    lam_x = inp.l0x / leg.ix_mm

    if inp.column_type == LACING:
        subtract = LACING_COEFF * inp.area_ratio
    else:
        subtract = inp.lambda1 ** 2

    term = lam_x ** 2 - subtract
    b_min = 2.0 * leg.bf

    if term > 0:
        lam_y_req = math.sqrt(term)
        iy_req = inp.l0y / lam_y_req
        b_pre = iy_req / ALPHA2
        b = math.ceil(max(b_pre, b_min) / 10.0) * 10.0
        return b, lam_y_req, b_pre, b_pre < b_min

    b = math.ceil(b_min / 10.0) * 10.0
    return b, 0.0, 0.0, True


# ---------------------------------------------------------------------------
# 验算
# ---------------------------------------------------------------------------
def _evaluate(inp: LatticeInput, leg: ChannelSection, b: float, mode: str) -> LatticeResult:
    geom = _geometry(leg, b)
    res = LatticeResult(mode=mode, inp=inp, leg=leg, b=b)
    res.A_total = geom.A
    res.Iy_total = geom.Iy
    res.iy = geom.iy

    res.lambda_x = inp.l0x / leg.ix_mm
    res.lambda_y = inp.l0y / geom.iy
    res.lambda_e = _converted_slenderness(res.lambda_y, inp)

    res.phi_x, warn_x = phi_coefficient(inp.grade, inp.section_class, res.lambda_x)
    res.phi_y, warn_y = phi_coefficient(inp.grade, inp.section_class, res.lambda_e)
    res.phi_min = min(res.phi_x, res.phi_y)
    res.table_ok = not (warn_x or warn_y)

    res.sigma_strength = inp.N * 1e3 / geom.A
    res.sigma_x = inp.N * 1e3 / (res.phi_x * geom.A)
    res.sigma_stability = inp.N * 1e3 / (res.phi_min * geom.A)

    res.spacing_ok = b > 0 and b >= 2.0 * leg.bf - 1e-9
    res.strength_ok = res.sigma_strength <= inp.sigma_allow + 1e-9
    res.stiffness_ok = max(res.lambda_x, res.lambda_e) <= inp.lambda_allow + 1e-9
    res.stability_ok = res.sigma_stability <= inp.sigma_allow + 1e-9
    res.ok = (res.spacing_ok and res.strength_ok and res.stiffness_ok
              and res.stability_ok and res.table_ok)

    res.utilization = max(
        res.sigma_strength / inp.sigma_allow,
        res.sigma_stability / inp.sigma_allow,
        max(res.lambda_x, res.lambda_e) / inp.lambda_allow,
    )

    notes = res.notes
    if not res.spacing_ok:
        notes.append(
            f"肢件间距 b = {b:.0f} mm 小于两倍翼缘宽度 2bf = {2 * leg.bf:.0f} mm，"
            "两肢件翼缘将相碰，间距无效。"
        )
    if not res.strength_ok:
        notes.append(
            f"强度不满足：σ = {res.sigma_strength:.1f} N/mm² > [σ] = {inp.sigma_allow:.0f} N/mm²。"
        )
    if not res.stiffness_ok:
        notes.append(
            f"刚度不满足：λmax = {max(res.lambda_x, res.lambda_e):.1f} > [λ] = {inp.lambda_allow:.0f}，"
            "应增大截面或肢件间距。"
        )
    if not res.stability_ok:
        notes.append(
            f"整体稳定不满足：σ = {res.sigma_stability:.1f} N/mm² > [σ] = {inp.sigma_allow:.0f} N/mm²，"
            "应增大截面或调整间距。"
        )
    if not res.table_ok:
        notes.append("长细比超出稳定系数表范围（λ > 120），φ1 按 λ = 120 取值，结果仅供参考。")
    if inp.column_type == LACING and not 5.0 <= inp.area_ratio <= 6.0:
        notes.append("缀条柱 A/A1 的经验值通常取 5~6，当前取值偏离经验范围。")
    return res


def check(inp: LatticeInput, leg: ChannelSection, b: float) -> LatticeResult:
    """指定肢件型号与间距，进行强度、刚度与稳定验算。"""
    return _evaluate(inp, leg, b, mode="check")


def design(inp: LatticeInput) -> LatticeResult:
    """自动选型并确定肢件间距。

    按实轴稳定要求初选截面积与回转半径，自小到大逐级试算，
    返回第一组满足全部验算要求的肢件与间距；若均不满足，返回利用率最低的一组。
    """
    phi0, _ = phi_coefficient(inp.grade, inp.section_class, inp.assumed_lambda)
    A_req = inp.N * 1e3 / (phi0 * inp.sigma_allow)
    A_leg_req = A_req / 2.0
    ix_req = inp.l0x / inp.assumed_lambda
    iy_req = inp.l0y / inp.assumed_lambda

    pool = list(channels_for(inp.series))
    candidates = [s for s in pool if s.area_mm2 >= A_leg_req and s.ix_mm >= ix_req]
    if not candidates:
        # 放宽回转半径要求，仅按面积筛选
        candidates = [s for s in pool if s.area_mm2 >= A_leg_req]
    if not candidates:
        candidates = [max(pool, key=lambda s: s.area_mm2)]
    candidates.sort(key=lambda s: s.area_mm2)

    trials: list[str] = []
    best: LatticeResult | None = None
    for leg in candidates:
        b, lam_y_req, b_pre, min_governed = _spacing_for(leg, inp)
        res = _evaluate(inp, leg, b, mode="design")
        res.phi_assumed = phi0
        res.A_req = A_req
        res.A_leg_req = A_leg_req
        res.ix_req = ix_req
        res.iy_req = iy_req
        res.lam_y_req = lam_y_req
        res.b_prelim = b_pre
        res.b_governed_by_min = min_governed
        trials.append(f"{leg.label} → {'满足' if res.ok else '不满足'}")
        if res.ok:
            res.trials = trials
            return res
        if best is None or (res.spacing_ok, -res.utilization) > (best.spacing_ok,
                                                                 -best.utilization):
            best = res

    assert best is not None
    best.trials = trials
    if len(trials) > 1:
        best.notes.append("已按面积由小到大逐级试算，均未完全满足；以上为利用率最低的方案。")
    return best


# ---------------------------------------------------------------------------
# 计算书
# ---------------------------------------------------------------------------
def _n(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}"


def build_report(res: LatticeResult) -> str:
    """生成完整计算书（纯文本）。"""
    inp = res.inp
    leg = res.leg
    is_design = res.mode == "design"
    title = "双肢缀条柱" if inp.column_type == LACING else "双肢缀板柱"
    lines: list[str] = []

    lines.append(f"【{title} · {'自动设计' if is_design else '指定截面验算'}】")
    lines.append("")
    lines.append("一、设计条件")
    lines.append(f"  轴心压力 N = {_n(inp.N)} kN")
    lines.append(f"  计算长度 l0x = {_n(inp.l0x, 0)} mm，l0y = {_n(inp.l0y, 0)} mm")
    lines.append(
        f"  钢材 {inp.grade}（{inp.section_class} 类截面），"
        f"[σ] = {_n(inp.sigma_allow, 0)} N/mm²，[λ] = {_n(inp.lambda_allow, 0)}"
    )
    if inp.column_type == LACING:
        lines.append(f"  缀条面积比 A/A1 = {_n(inp.area_ratio, 1)}（经验值 5~6）")
    else:
        lines.append(f"  分肢长细比 λ1 = {_n(inp.lambda1, 1)}（经验值 30）")
    lines.append("")

    if is_design:
        lines.append("二、肢件选型（按实轴稳定要求）")
        lines.append(
            f"  1. 假设长细比 λ = {_n(inp.assumed_lambda)}，"
            f"查 φ1 表得 φ1x = {_n(res.phi_assumed, 3)}"
        )
        lines.append("  2. 所需截面面积：")
        lines.append(
            f"     A ≥ N/(φ1x[σ]) = {_n(inp.N)}×10³/({_n(res.phi_assumed, 3)}×"
            f"{_n(inp.sigma_allow, 0)}) = {_n(res.A_req)} mm²"
        )
        lines.append(f"     单肢所需面积 A/2 = {_n(res.A_leg_req)} mm²")
        lines.append("  3. 所需回转半径：")
        lines.append(
            f"     ix ≥ l0x/λ = {_n(inp.l0x, 0)}/{_n(inp.assumed_lambda)} = {_n(res.ix_req)} mm"
        )
        lines.append(
            f"     iy ≥ l0y/λ = {_n(inp.l0y, 0)}/{_n(inp.assumed_lambda)} = {_n(res.iy_req)} mm"
            "（iy 由肢件间距调整）"
        )
        lines.append(
            f"  4. 选用 {leg.label}：A = {_n(leg.A, 2)} cm²，Ix = {_n(leg.Ix)} cm⁴，"
            f"ix = {_n(leg.ix, 2)} cm"
        )
        lines.append(
            f"  5. 实轴长细比 λx = l0x/ix = {_n(inp.l0x, 0)}/{_n(leg.ix_mm)} "
            f"= {_n(res.lambda_x)}"
        )
        if len(res.trials) > 1:
            lines.append(f"     试算过程：{'；'.join(res.trials)}")
        lines.append("")

        lines.append("三、肢件间距（按等稳定原则 λey = λx）")
        if res.lam_y_req > 0:
            if inp.column_type == LACING:
                sub = f"{_n(LACING_COEFF * inp.area_ratio)}"
                formula = f"√(λx² − 27A/A1) = √({_n(res.lambda_x)}² − {sub})"
            else:
                sub = f"{_n(inp.lambda1)}²"
                formula = f"√(λx² − λ1²) = √({_n(res.lambda_x)}² − {sub})"
            lines.append(f"  1. λy = {formula} = {_n(res.lam_y_req)}")
            lines.append(
                f"  2. iy = l0y/λy = {_n(inp.l0y, 0)}/{_n(res.lam_y_req)} = "
                f"{_n(inp.l0y / res.lam_y_req)} mm"
            )
            lines.append(
                f"  3. b = iy/α2 = {_n(inp.l0y / res.lam_y_req)}/0.38 = {_n(res.b_prelim)} mm"
            )
        else:
            lines.append(
                "  1. λx² 小于缀材换算项，无法按等稳定原则反算间距，按构造最小间距取值。"
            )
        if res.b_governed_by_min:
            lines.append(
                f"  4. 为保证两肢件翼缘不重叠，取 b ≥ 2bf = {_n(2 * leg.bf, 0)} mm，"
                f"最终取 b = {_n(res.b, 0)} mm"
            )
        else:
            lines.append(f"  4. 间距向上取整为 10 mm 的倍数：取 b = {_n(res.b, 0)} mm")
        lines.append("")
    else:
        lines.append("二、肢件与间距")
        lines.append(
            f"  肢件：2 × {leg.label}（A = {_n(leg.A, 2)} cm²/根，"
            f"Ix = {_n(leg.Ix)} cm⁴，ix = {_n(leg.ix, 2)} cm）"
        )
        lines.append(f"  肢件间距 b = {_n(res.b, 0)} mm")
        lines.append(
            f"  实轴长细比 λx = l0x/ix = {_n(inp.l0x, 0)}/{_n(leg.ix_mm)} = {_n(res.lambda_x)}"
        )
        lines.append("")

    lines.append(f"{'四' if is_design else '三'}、绕虚轴的截面几何特性")
    lines.append(
        "  1. Iy = 2[Iy,肢 + A(b/2 − z0)²]"
    )
    lines.append(
        f"       = 2[{_n(leg.Iy)} + {_n(leg.A, 2)}×({_n(res.b / 20)} − {_n(leg.z0, 2)})²]"
        f" = {_n(res.Iy_total / 1e4)} cm⁴"
    )
    lines.append(
        f"  2. iy = √(Iy/(2A)) = √({_n(res.Iy_total / 1e4)}/(2×{_n(leg.A, 2)}))"
        f" = {_n(res.iy / 10, 2)} cm = {_n(res.iy)} mm"
    )
    lines.append(
        f"  3. λy = l0y/iy = {_n(inp.l0y, 0)}/{_n(res.iy)} = {_n(res.lambda_y)}"
    )
    if inp.column_type == LACING:
        lines.append(
            f"  4. 换算长细比 λey = √(λy² + 27A/A1)"
            f" = √({_n(res.lambda_y)}² + {_n(LACING_COEFF * inp.area_ratio)})"
            f" = {_n(res.lambda_e)}"
        )
    else:
        lines.append(
            f"  4. 换算长细比 λey = √(λy² + λ1²)"
            f" = √({_n(res.lambda_y)}² + {_n(inp.lambda1)}²) = {_n(res.lambda_e)}"
        )
    lines.append("")

    lines.append(f"{'五' if is_design else '四'}、验算")
    def mark(ok: bool) -> str:
        return "√ 满足" if ok else "× 不满足"
    lines.append(
        f"  1. 强度：σ = N/An = {_n(inp.N)}×10³/{_n(res.A_total, 0)}"
        f" = {_n(res.sigma_strength)} N/mm² ≤ [σ] = {_n(inp.sigma_allow, 0)}"
        f"   {mark(res.strength_ok)}"
    )
    lines.append("     （An 取毛截面，肢件无削弱）")
    lines.append(
        f"  2. 刚度：λmax = max(λx, λey) = max({_n(res.lambda_x)}, {_n(res.lambda_e)})"
        f" = {_n(max(res.lambda_x, res.lambda_e))} ≤ [λ] = {_n(inp.lambda_allow, 0)}"
        f"   {mark(res.stiffness_ok)}"
    )
    lines.append("  3. 稳定：")
    lines.append(f"     φ1x = φ({_n(res.lambda_x)}) = {_n(res.phi_x, 3)}")
    lines.append(f"     φ1y = φ({_n(res.lambda_e)}) = {_n(res.phi_y, 3)}")
    lines.append(f"     φ1 = min(φ1x, φ1y) = {_n(res.phi_min, 3)}")
    lines.append(
        f"     对实轴：σx = N/(φ1x A) = {_n(inp.N)}×10³/({_n(res.phi_x, 3)}×"
        f"{_n(res.A_total, 0)}) = {_n(res.sigma_x)} N/mm²"
        f" ≤ [σ] = {_n(inp.sigma_allow, 0)}"
    )
    sigma_y = inp.N * 1e3 / (res.phi_y * res.A_total)
    lines.append(
        f"     对虚轴：σy = N/(φ1y A) = {_n(inp.N)}×10³/({_n(res.phi_y, 3)}×"
        f"{_n(res.A_total, 0)}) = {_n(sigma_y)} N/mm²"
        f" ≤ [σ] = {_n(inp.sigma_allow, 0)}"
    )
    lines.append(
        f"     整体：σ = N/(φ1 A) = {_n(inp.N)}×10³/({_n(res.phi_min, 3)}×"
        f"{_n(res.A_total, 0)}) = {_n(res.sigma_stability)} N/mm²"
        f" ≤ [σ] = {_n(inp.sigma_allow, 0)}   {mark(res.stability_ok)}"
    )
    if not res.spacing_ok:
        lines.append(f"  4. 间距：× 不满足（b = {_n(res.b, 0)} mm < 2bf = {_n(2 * leg.bf, 0)} mm）")
    lines.append("")

    if res.ok:
        lines.append("结论：强度、刚度与整体稳定均满足要求。")
    else:
        failed = []
        if not res.spacing_ok:
            failed.append("间距")
        if not res.strength_ok:
            failed.append("强度")
        if not res.stiffness_ok:
            failed.append("刚度")
        if not res.stability_ok:
            failed.append("整体稳定")
        if not res.table_ok:
            failed.append("长细比超出稳定系数表范围")
        lines.append(f"结论：不满足要求（{'、'.join(failed) or '存在无效参数'}）。")
        for note in res.notes:
            lines.append(f"  · {note}")

    lines.append("")
    lines.append("注：本计算书完成肢件选型、间距确定及强度/刚度/稳定验算；")
    lines.append("    缀材（缀条或缀板）的规格及其连接需另行设计。")
    return "\n".join(lines)
