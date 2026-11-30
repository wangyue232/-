"""受弯构件正截面受弯承载力计算（单筋矩形截面）。

计算依据：GB 50010-2010《混凝土结构设计规范》。

基本公式
--------
截面有效高度      h0 = h - as
受压区高度        x = fy * As / (α1 * fc * b)
受弯承载力        Mu = α1 * fc * b * x * (h0 - x / 2)
截面抵抗矩系数    αs = γ0 * M / (α1 * fc * b * h0²)
相对受压区高度    ξ = 1 - sqrt(1 - 2 * αs) = x / h0
所需钢筋面积      As = α1 * fc * b * x / fy

限制条件
--------
1) ξ ≤ ξb —— 防止超筋（脆性破坏）
2) As ≥ As_min —— 满足最小配筋率 ρmin = max(0.2%, 0.45·ft/fy)

单位约定：截面尺寸、as、As 用 mm；弯矩用 kN·m；强度用 N/mm²。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from app import data


@dataclass
class FlexureResult:
    """单筋矩形截面正截面受弯计算的结果结构。

    ``mode`` 为 "design"（已知弯矩求配筋）或 "check"（已知配筋验算承载力）。
    ``ok`` 为 False 时表示存在超筋等不满足规范要求的情况，详见 ``notes``。
    """

    mode: str
    concrete: str
    steel: str
    b: float          # 截面宽 mm
    h: float          # 截面高 mm
    as_: float        # 受拉钢筋合力点至受拉边缘距离 mm
    h0: float         # 截面有效高度 mm
    fc: float         # N/mm²
    ft: float         # N/mm²
    fy: float         # N/mm²
    alpha1: float
    xi_b: float
    rho_min: float    # 最小配筋率
    As_min: float     # 最小配筋面积 mm²

    M: float = 0.0    # 设计弯矩 kN·m（design 模式）
    As: float = 0.0   # 配筋面积 mm²
    Mu: float = 0.0   # 承载力 kN·m（check 模式）
    x: float = 0.0    # 受压区高度 mm
    xi: float = 0.0   # 相对受压区高度
    alpha_s: float = 0.0
    rho: float = 0.0  # 实际配筋率（按 b·h0 计）

    ok: bool = True
    notes: list[str] = field(default_factory=list)


def _material(concrete: str, steel: str):
    fc = data.CONCRETE_FC[concrete]
    ft = data.CONCRETE_FT[concrete]
    fy = data.STEEL_FY[steel]
    alpha1 = data.CONCRETE_ALPHA1[concrete]
    xi_b = data.STEEL_XIB[steel]
    return fc, ft, fy, alpha1, xi_b


def _base(concrete: str, steel: str, b: float, h: float, as_: float) -> dict:
    fc, ft, fy, alpha1, xi_b = _material(concrete, steel)
    h0 = h - as_
    rho_min = max(0.002, 0.45 * ft / fy)
    As_min = rho_min * b * h
    return {
        "concrete": concrete, "steel": steel, "b": b, "h": h, "as_": as_,
        "h0": h0, "fc": fc, "ft": ft, "fy": fy, "alpha1": alpha1,
        "xi_b": xi_b, "rho_min": rho_min, "As_min": As_min,
    }


def design(concrete: str, steel: str, b: float, h: float, as_: float,
           M: float, gamma0: float = 1.0) -> FlexureResult:
    """已知弯矩设计值 M，求所需受拉钢筋面积 As。

    参数
    ----
    M : 弯矩设计值（kN·m）
    gamma0 : 结构重要性系数，默认 1.0
    """
    r = _base(concrete, steel, b, h, as_)
    res = FlexureResult(mode="design", M=M, **r)
    notes: list[str] = []

    # 截面抵抗矩系数
    res.alpha_s = gamma0 * M * 1e6 / (res.alpha1 * res.fc * b * res.h0 ** 2)

    if res.alpha_s <= 0:
        res.ok = False
        notes.append("弯矩设计值 M 必须为正数。")
        res.notes = notes
        return res

    # 相对受压区高度（αs ≥ 0.5 时单筋截面已无实数解，直接判超筋）
    if res.alpha_s >= 0.5:
        res.ok = False
        notes.append(
            "截面尺寸严重不足（αs ≥ 0.5），单筋截面无法满足，"
            "应加大截面或提高混凝土强度等级（或改用双筋截面）。"
        )
        res.xi = res.xi_b
        res.x = res.xi * res.h0
    else:
        res.xi = 1 - (1 - 2 * res.alpha_s) ** 0.5
        res.x = res.xi * res.h0
        if res.xi > res.xi_b:
            res.ok = False
            notes.append(
                f"ξ = {res.xi:.3f} > ξb = {res.xi_b:.3f}，超筋！"
                "截面尺寸偏小，应加大截面或提高混凝土强度等级（或改用双筋截面）。"
            )
            res.xi = res.xi_b
            res.x = res.xi * res.h0

    # 所需钢筋面积
    res.As = res.alpha1 * res.fc * b * res.x / res.fy
    res.rho = res.As / (b * res.h0)

    if res.As < res.As_min:
        notes.append(
            f"计算配筋 As = {res.As:.0f} mm² 小于最小配筋 As,min = {res.As_min:.0f} mm²，"
            f"按构造要求取 As,min（ρmin = {res.rho_min * 100:.3f}%）。"
        )
        res.As = res.As_min
        res.rho = res.As / (b * res.h0)
    elif res.ok:
        notes.append("ξ ≤ ξb 且 As ≥ As,min，满足要求。")

    res.notes = notes
    return res


def check(concrete: str, steel: str, b: float, h: float, as_: float,
          As: float, gamma0: float = 1.0) -> FlexureResult:
    """已知受拉钢筋面积 As，验算正截面受弯承载力 Mu。

    参数
    ----
    As : 受拉钢筋面积（mm²）
    gamma0 : 结构重要性系数，默认 1.0
    """
    r = _base(concrete, steel, b, h, as_)
    res = FlexureResult(mode="check", As=As, **r)
    notes: list[str] = []

    if As <= 0:
        res.ok = False
        notes.append("钢筋面积 As 必须为正数。")
        res.notes = notes
        return res

    res.rho = As / (b * res.h0)
    if As < res.As_min:
        notes.append(
            f"实际配筋 As = {As:.0f} mm² 小于最小配筋 As,min = {res.As_min:.0f} mm²，"
            "不满足最小配筋率要求（少筋）。"
        )
        res.ok = False

    # 受压区高度
    res.x = res.fy * As / (res.alpha1 * res.fc * b)
    res.xi = res.x / res.h0

    if res.xi > res.xi_b:
        notes.append(
            f"ξ = {res.xi:.3f} > ξb = {res.xi_b:.3f}，超筋破坏（脆性），"
            "实际承载力按界限受压区高度取值。"
        )
        res.ok = False
        res.xi = res.xi_b
        res.x = res.xi * res.h0

    res.Mu = res.alpha1 * res.fc * b * res.x * (res.h0 - res.x / 2) / 1e6

    if res.ok:
        notes.append("满足 ξ ≤ ξb 与最小配筋率要求。")

    res.notes = notes
    return res
