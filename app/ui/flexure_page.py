"""受弯构件 · 正截面受弯承载力页面。"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app import data
from app.calc import flexure
from app.ui.base import (
    combo_box,
    form_rows,
    make_card,
    number_input,
    section_title,
    vlayout,
)

CONCRETE_GRADES = list(data.CONCRETE_FC.keys())
STEEL_GRADES = list(data.STEEL_FY.keys())


class FlexurePage(QWidget):
    """单筋矩形截面正截面受弯计算页。"""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._build()

    # ------------------------------------------------------------------ UI
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        content.setMaximumWidth(820)
        outer = QVBoxLayout(content)
        outer.setContentsMargins(44, 36, 44, 48)
        outer.setSpacing(18)

        # 标题区
        title = QLabel("受弯构件 · 正截面受弯承载力")
        title.setObjectName("pageTitle")
        subtitle = QLabel("单筋矩形截面 · 计算依据 GB 50010-2010《混凝土结构设计规范》")
        subtitle.setObjectName("pageSubtitle")
        outer.addWidget(title)
        outer.addWidget(subtitle)

        # 模式切换（分段按钮）
        seg_row = QHBoxLayout()
        seg_row.setSpacing(8)
        self.btn_design = QPushButton("配筋计算（已知 M 求 As）")
        self.btn_check = QPushButton("承载力验算（已知 As 求 Mu）")
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        for b in (self.btn_design, self.btn_check):
            b.setObjectName("segment")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            self._group.addButton(b)
            seg_row.addWidget(b)
        self.btn_design.setChecked(True)
        self._group.buttonClicked.connect(self._on_mode_changed)
        outer.addLayout(seg_row)

        # 卡片：截面与材料
        card_material = make_card()
        lay = vlayout()
        lay.addWidget(section_title("截面与材料"))
        self.cb_concrete = combo_box(CONCRETE_GRADES, current=CONCRETE_GRADES.index("C30"))
        self.cb_steel = combo_box(STEEL_GRADES, current=STEEL_GRADES.index("HRB400"))
        self.in_b = number_input(value=250, decimals=0, suffix="mm")
        self.in_h = number_input(value=500, decimals=0, suffix="mm")
        self.in_as = number_input(value=40, decimals=0, suffix="mm")
        lay.addWidget(form_rows([
            ("混凝土强度等级", self.cb_concrete),
            ("钢筋等级", self.cb_steel),
            ("截面宽度 b", self.in_b),
            ("截面高度 h", self.in_h),
            ("受拉筋合力点至边缘 aₛ", self.in_as),
        ]))
        card_material.setLayout(lay)
        outer.addWidget(card_material)

        # 卡片：荷载（两种模式共用一张卡，内部用 StackedWidget 切换）
        card_load = make_card()
        lay_load = vlayout()
        lay_load.addWidget(section_title("荷载 / 配筋"))
        self.stack = QStackedWidget()

        # 设计模式子表单
        self.in_M = number_input(value=100, decimals=1, suffix="kN·m")
        self.in_gamma0 = number_input(value=1.0, minimum=0.5, maximum=1.5, decimals=2)
        design_form = form_rows([
            ("弯矩设计值 M", self.in_M),
            ("结构重要性系数 γ₀", self.in_gamma0),
        ])
        self.stack.addWidget(design_form)

        # 复核模式子表单
        self.in_As = number_input(value=1200, decimals=0, suffix="mm²")
        check_form = form_rows([
            ("受拉钢筋面积 As", self.in_As),
        ])
        self.stack.addWidget(check_form)

        lay_load.addWidget(self.stack)
        card_load.setLayout(lay_load)
        outer.addWidget(card_load)

        # 计算按钮
        self.btn_calc = QPushButton("计 算")
        self.btn_calc.setObjectName("primary")
        self.btn_calc.setCursor(Qt.PointingHandCursor)
        self.btn_calc.setFixedWidth(160)
        self.btn_calc.clicked.connect(self._compute)
        btn_row = QHBoxLayout()
        btn_row.addWidget(self.btn_calc)
        btn_row.addStretch(1)
        outer.addLayout(btn_row)

        # 结果卡片
        self.card_result = make_card()
        lay_result = vlayout()
        lay_result.addWidget(section_title("计算结果"))
        self.result_body = QVBoxLayout()
        self.result_body.setSpacing(10)
        lay_result.addLayout(self.result_body)
        self.card_result.setLayout(lay_result)
        outer.addWidget(self.card_result)

        outer.addStretch(1)

        scroll.setWidget(content)
        scroll.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        root.addWidget(scroll)

        self._reset_result()

    # -------------------------------------------------------------- 逻辑
    def _on_mode_changed(self, btn: QPushButton):
        self.stack.setCurrentIndex(0 if btn is self.btn_design else 1)
        self._reset_result()

    def _reset_result(self):
        self._clear_result()
        lbl = QLabel("在左侧填写参数后，点击上方「计算」查看结果。")
        lbl.setObjectName("note")
        self.result_body.addWidget(lbl)

    def _clear_result(self):
        while self.result_body.count():
            item = self.result_body.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _compute(self):
        concrete = self.cb_concrete.currentText()
        steel = self.cb_steel.currentText()
        b = self.in_b.value()
        h = self.in_h.value()
        as_ = self.in_as.value()

        if b <= 0 or h <= 0 or h <= as_:
            self._show_error("截面尺寸无效：需满足 b > 0、h > 0 且 h > aₛ。")
            return

        if self.btn_design.isChecked():
            M = self.in_M.value()
            if M <= 0:
                self._show_error("弯矩设计值 M 必须为正数。")
                return
            res = flexure.design(concrete, steel, b, h, as_, M, self.in_gamma0.value())
        else:
            As = self.in_As.value()
            if As <= 0:
                self._show_error("钢筋面积 As 必须为正数。")
                return
            res = flexure.check(concrete, steel, b, h, as_, As)

        self._show_result(res)

    def _show_error(self, msg: str):
        self._clear_result()
        lbl = QLabel("✗  " + msg)
        lbl.setObjectName("conclusionBad")
        lbl.setWordWrap(True)
        self.result_body.addWidget(lbl)

    def _show_result(self, res: flexure.FlexureResult):
        self._clear_result()

        # 结论
        conclusion = QLabel("✓  满足规范要求" if res.ok else "✗  不满足规范要求")
        conclusion.setObjectName("conclusionOk" if res.ok else "conclusionBad")
        self.result_body.addWidget(conclusion)

        # 主要结果
        if res.mode == "design":
            main_label = "所需受拉钢筋面积 As"
            main_value = f"{res.As:.0f}"
            main_unit = "mm²"
        else:
            main_label = "正截面受弯承载力 Mu"
            main_value = f"{res.Mu:.2f}"
            main_unit = "kN·m"
        self.result_body.addWidget(self._result_row(
            main_label, main_value, main_unit, accent=True))

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background: #E5E5EA; max-height: 1px; border: none;")
        self.result_body.addWidget(line)

        # 明细
        rows = [
            ("截面有效高度 h₀", f"{res.h0:.0f} mm"),
            ("受压区高度 x", f"{res.x:.1f} mm"),
            ("相对受压区高度 ξ", f"{res.xi:.3f}（界限 ξb = {res.xi_b:.3f}）"),
            ("实际配筋率 ρ", f"{res.rho * 100:.3f}%（最小 ρmin = {res.rho_min * 100:.3f}%）"),
            ("最小配筋面积 As,min", f"{res.As_min:.0f} mm²"),
        ]
        for label, value in rows:
            self.result_body.addWidget(self._result_row(label, value))

        # 备注
        for note in res.notes:
            lbl = QLabel("·  " + note)
            lbl.setObjectName("note")
            lbl.setWordWrap(True)
            self.result_body.addWidget(lbl)

    def _result_row(self, label: str, value: str, unit: str = "", accent: bool = False) -> QWidget:
        w = QWidget()
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)

        lbl = QLabel(label)
        lbl.setObjectName("resultLabel")
        val = QLabel(value)
        val.setObjectName("resultValueAccent" if accent else "resultValue")
        row.addWidget(lbl)
        row.addStretch(1)
        row.addWidget(val)
        if unit:
            u = QLabel(unit)
            u.setObjectName("resultUnit")
            row.addWidget(u)
        return w
