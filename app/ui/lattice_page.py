"""钢结构 · 双肢格构柱（轴心受压）设计与验算页面。"""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app import data
from app.calc import lattice
from app.sections import ALL_CHANNELS, ALL_SERIES, LIGHT, ORDINARY
from app.ui.base import (
    ComboBox,
    form_rows,
    make_card,
    number_input,
    section_title,
    vlayout,
)
from app.ui.lattice_sketch import LatticeSketch

COLUMN_TYPES = [lattice.OVAL, lattice.LACING]
GRADES = ["Q235", "16Mn"]
SECTION_CLASSES = [("a 类", "a"), ("b 类", "b"), ("c 类", "c")]
SERIES = [ALL_SERIES, ORDINARY, LIGHT]


class LatticePage(QWidget):
    """双肢格构柱：肢件选型、间距确定与验算。"""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._result: lattice.LatticeResult | None = None
        self._report_text = ""
        self._build()

    # ------------------------------------------------------------------ UI
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        content.setMaximumWidth(900)
        outer = QVBoxLayout(content)
        outer.setContentsMargins(36, 36, 36, 48)
        outer.setSpacing(18)

        title = QLabel("钢结构 · 双肢格构柱设计")
        title.setObjectName("pageTitle")
        subtitle = QLabel(
            "轴心受压 · 缀条柱 / 缀板柱 · 肢件选型与间距确定（容许应力法）"
        )
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)
        outer.addWidget(title)
        outer.addWidget(subtitle)

        outer.addWidget(self._build_condition_card())
        outer.addWidget(self._build_mode_card())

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

        outer.addWidget(self._build_result_card())
        outer.addStretch(1)

        scroll.setWidget(content)
        scroll.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        root.addWidget(scroll)

        self._reset_result()

    # ------------------------------------------------------------ 设计条件
    def _build_condition_card(self) -> QFrame:
        card = make_card()
        lay = vlayout()
        lay.addWidget(section_title("设计条件"))

        self.cb_type = ComboBox()
        self.cb_type.addItems(COLUMN_TYPES)
        self.cb_type.setFixedWidth(140)
        self.cb_type.currentTextChanged.connect(self._on_type_changed)

        self.cb_grade = ComboBox()
        self.cb_grade.addItems(GRADES)
        self.cb_grade.setCurrentText("16Mn")
        self.cb_grade.setFixedWidth(140)
        self.cb_grade.currentTextChanged.connect(self._on_grade_changed)

        self.cb_class = ComboBox()
        self.cb_class.addItems([text for text, _ in SECTION_CLASSES])
        self.cb_class.setCurrentIndex(1)
        self.cb_class.setFixedWidth(140)

        self.cb_series = ComboBox()
        self.cb_series.addItems(SERIES)
        self.cb_series.setFixedWidth(140)

        self.in_N = number_input(value=400, minimum=1, maximum=1e6, decimals=1,
                                 suffix="kN", width=140)
        self.in_l0x = number_input(value=2800, minimum=100, maximum=1e5, decimals=0,
                                   suffix="mm", width=140)
        self.in_l0y = number_input(value=2800, minimum=100, maximum=1e5, decimals=0,
                                   suffix="mm", width=140)
        self.in_sigma = number_input(value=data.STEEL_ALLOWABLE["16Mn"], minimum=1,
                                     maximum=1000, decimals=0, suffix="N/mm²", width=140)

        left = form_rows([
            ("构件类型", self.cb_type),
            ("钢材", self.cb_grade),
            ("截面类别", self.cb_class),
            ("槽钢系列", self.cb_series),
        ])
        right = form_rows([
            ("轴心压力 N", self.in_N),
            ("计算长度 l0x", self.in_l0x),
            ("计算长度 l0y", self.in_l0y),
            ("容许应力 [σ]", self.in_sigma),
        ])
        lay.addWidget(self._two_columns(left, right))

        # 计算参数
        self.in_lam_allow = number_input(value=100, minimum=10, maximum=300, decimals=0,
                                         width=140)
        self.in_lam_assumed = number_input(value=70, minimum=10, maximum=300, decimals=1,
                                           width=140)
        self.in_lam_assumed.setToolTip("自动选型设计时用于初选截面的假设长细比")
        self.in_lambda1 = number_input(value=30, minimum=5, maximum=100, decimals=1,
                                       width=140)
        self.in_lambda1.setToolTip("缀板柱经验值：λ1 = 30")
        self.in_ratio = number_input(value=5.5, minimum=1, maximum=20, decimals=1,
                                     width=140)
        self.in_ratio.setToolTip("缀条柱经验值：A/A1 = 5~6")
        self.in_ratio.setEnabled(False)  # 默认缀板柱

        params_left = form_rows([
            ("容许长细比 [λ]", self.in_lam_allow),
            ("假设长细比 λ", self.in_lam_assumed),
        ])
        params_right = form_rows([
            ("分肢长细比 λ1", self.in_lambda1),
            ("缀条面积比 A/A1", self.in_ratio),
        ])
        lay.addWidget(self._two_columns(params_left, params_right))

        card.setLayout(lay)
        return card

    @staticmethod
    def _two_columns(left: QWidget, right: QWidget) -> QWidget:
        w = QWidget()
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(32)
        row.addWidget(left, 1)
        row.addWidget(right, 1)
        return w

    # ------------------------------------------------------------ 计算方式
    def _build_mode_card(self) -> QFrame:
        card = make_card()
        lay = vlayout()
        lay.addWidget(section_title("计算方式"))

        seg_row = QHBoxLayout()
        seg_row.setSpacing(8)
        self.btn_design = QPushButton("自动选型设计")
        self.btn_check = QPushButton("指定截面验算")
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        for b in (self.btn_design, self.btn_check):
            b.setObjectName("segment")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            self._group.addButton(b)
            seg_row.addWidget(b)
        self.btn_design.setChecked(True)
        seg_row.addStretch(1)
        self._group.buttonClicked.connect(self._on_mode_changed)
        lay.addLayout(seg_row)

        self.mode_stack = QStackedWidget()

        hint = QLabel(
            "程序在所选系列中按实轴稳定要求初选肢件，再按等稳定原则（λey = λx）"
            "确定肢件间距，并完成强度、刚度与整体稳定验算。"
        )
        hint.setObjectName("note")
        hint.setWordWrap(True)
        hint_w = QWidget()
        hint_lay = QVBoxLayout(hint_w)
        hint_lay.setContentsMargins(0, 0, 0, 0)
        hint_lay.addWidget(hint)
        self.mode_stack.addWidget(hint_w)

        self.cb_leg = ComboBox()
        self.cb_leg.setFixedWidth(250)
        for sec in ALL_CHANNELS:
            self.cb_leg.addItem(sec.label, sec)
        self.cb_leg.setCurrentIndex(
            next(i for i, s in enumerate(ALL_CHANNELS) if s.label == "轻型槽钢 [12")
        )
        self.in_b = number_input(value=150, minimum=20, maximum=5000, decimals=0,
                                 suffix="mm", width=140)
        self.in_b.setSingleStep(10)
        check_w = form_rows([
            ("肢件型号", self.cb_leg),
            ("肢件间距 b", self.in_b),
        ])
        self.mode_stack.addWidget(check_w)

        lay.addWidget(self.mode_stack)
        card.setLayout(lay)
        return card

    # -------------------------------------------------------------- 结果
    def _build_result_card(self) -> QFrame:
        card = make_card()
        lay = vlayout()
        lay.addWidget(section_title("计算结果"))

        top = QHBoxLayout()
        top.setSpacing(18)
        self.result_body = QVBoxLayout()
        self.result_body.setSpacing(10)
        body_w = QWidget()
        body_w.setLayout(self.result_body)
        self.result_body.setContentsMargins(0, 0, 0, 0)
        top.addWidget(body_w, 1)

        self.sketch = LatticeSketch()
        self.sketch.hide()
        top.addWidget(self.sketch, 0, Qt.AlignTop)
        lay.addLayout(top)

        report_header = QHBoxLayout()
        self.report_title = section_title("完整计算过程")
        self.btn_copy = QPushButton("复制计算书")
        self.btn_copy.setObjectName("segment")
        self.btn_copy.setCursor(Qt.PointingHandCursor)
        self.btn_copy.clicked.connect(self._copy_report)
        self.btn_copy.hide()
        report_header.addWidget(self.report_title)
        report_header.addStretch(1)
        report_header.addWidget(self.btn_copy)
        self.report_title.hide()
        lay.addLayout(report_header)

        self.report_view = QPlainTextEdit()
        self.report_view.setObjectName("report")
        self.report_view.setReadOnly(True)
        font = QFont()
        font.setFamilies(["Cascadia Mono", "Consolas", "Microsoft YaHei UI"])
        font.setStyleHint(QFont.Monospace)
        font.setPointSize(10)
        self.report_view.setFont(font)
        self.report_view.setMinimumHeight(380)
        self.report_view.hide()
        lay.addWidget(self.report_view)

        card.setLayout(lay)
        return card

    # -------------------------------------------------------------- 交互
    def _current_class(self) -> str:
        return SECTION_CLASSES[self.cb_class.currentIndex()][1]

    def _on_type_changed(self, text: str):
        is_laced = text == lattice.LACING
        self.in_lambda1.setEnabled(not is_laced)
        self.in_ratio.setEnabled(is_laced)

    def _on_grade_changed(self, grade: str):
        if grade in data.STEEL_ALLOWABLE:
            self.in_sigma.setValue(data.STEEL_ALLOWABLE[grade])

    def _on_mode_changed(self, btn: QPushButton):
        self.mode_stack.setCurrentIndex(0 if btn is self.btn_design else 1)
        self._reset_result()

    def _reset_result(self):
        self._result = None
        self._report_text = ""
        self.sketch.hide()
        self.report_title.hide()
        self.report_view.hide()
        self.btn_copy.hide()
        self._clear_result()
        lbl = QLabel("填写设计条件后，点击上方「计算」查看结果。")
        lbl.setObjectName("note")
        self.result_body.addWidget(lbl)

    def _clear_result(self):
        while self.result_body.count():
            item = self.result_body.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

    def _read_input(self) -> lattice.LatticeInput | None:
        inp = lattice.LatticeInput(
            column_type=self.cb_type.currentText(),
            grade=self.cb_grade.currentText(),
            section_class=self._current_class(),
            N=self.in_N.value(),
            l0x=self.in_l0x.value(),
            l0y=self.in_l0y.value(),
            sigma_allow=self.in_sigma.value(),
            lambda_allow=self.in_lam_allow.value(),
            series=self.cb_series.currentText(),
            assumed_lambda=self.in_lam_assumed.value(),
            lambda1=self.in_lambda1.value(),
            area_ratio=self.in_ratio.value(),
        )
        if inp.N <= 0 or inp.l0x <= 0 or inp.l0y <= 0:
            self._show_error("轴心压力 N 与计算长度 l0x、l0y 必须为正数。")
            return None
        if inp.sigma_allow <= 0 or inp.lambda_allow <= 0:
            self._show_error("容许应力 [σ] 与容许长细比 [λ] 必须为正数。")
            return None
        if self.btn_design.isChecked():
            if inp.assumed_lambda <= 0:
                self._show_error("假设长细比 λ 必须为正数。")
                return None
            if inp.column_type == lattice.LACING and inp.area_ratio <= 0:
                self._show_error("缀条面积比 A/A1 必须为正数。")
                return None
            if inp.column_type == lattice.OVAL and inp.lambda1 <= 0:
                self._show_error("分肢长细比 λ1 必须为正数。")
                return None
        elif self.in_b.value() <= 0:
            self._show_error("肢件间距 b 必须为正数。")
            return None
        return inp

    def _compute(self):
        inp = self._read_input()
        if inp is None:
            return
        if self.btn_design.isChecked():
            res = lattice.design(inp)
        else:
            res = lattice.check(inp, self.cb_leg.currentData(), self.in_b.value())
        self._show_result(res)

    def _show_error(self, msg: str):
        self._clear_result()
        self._reset_report_widgets()
        lbl = QLabel("×  " + msg)
        lbl.setObjectName("conclusionBad")
        lbl.setWordWrap(True)
        self.result_body.addWidget(lbl)

    def _reset_report_widgets(self):
        self._result = None
        self._report_text = ""
        self.sketch.hide()
        self.report_title.hide()
        self.report_view.hide()
        self.btn_copy.hide()

    # -------------------------------------------------------------- 结果
    def _show_result(self, res: lattice.LatticeResult):
        self._clear_result()
        self._result = res

        conclusion = QLabel("√  满足要求" if res.ok else "×  不满足要求")
        conclusion.setObjectName("conclusionOk" if res.ok else "conclusionBad")
        self.result_body.addWidget(conclusion)

        self.result_body.addWidget(self._result_row(
            "选用肢件" if res.mode == "design" else "验算肢件",
            f"2 × {res.leg.label}", accent=True))
        self.result_body.addWidget(self._result_row("肢件间距 b", f"{res.b:.0f}", "mm"))
        self.result_body.addWidget(self._result_row(
            "实轴长细比 λx", f"{res.lambda_x:.1f}"))
        self.result_body.addWidget(self._result_row(
            "换算长细比 λey", f"{res.lambda_e:.1f}"))

        line = QFrame()
        line.setObjectName("divider")
        self.result_body.addWidget(line)

        self.result_body.addWidget(self._check_row(
            "强度验算",
            f"σ = {res.sigma_strength:.1f} ≤ {res.inp.sigma_allow:.0f} N/mm²",
            res.strength_ok))
        self.result_body.addWidget(self._check_row(
            "刚度验算",
            f"λmax = {max(res.lambda_x, res.lambda_e):.1f} ≤ {res.inp.lambda_allow:.0f}",
            res.stiffness_ok))
        self.result_body.addWidget(self._check_row(
            "整体稳定",
            f"σ = {res.sigma_stability:.1f} ≤ {res.inp.sigma_allow:.0f} N/mm²",
            res.stability_ok))
        if not res.spacing_ok:
            self.result_body.addWidget(self._check_row(
                "间距构造", f"b = {res.b:.0f} < 2bf = {2 * res.leg.bf:.0f} mm", False))

        for note in res.notes:
            lbl = QLabel("·  " + note)
            lbl.setObjectName("note")
            lbl.setWordWrap(True)
            self.result_body.addWidget(lbl)

        if res.mode == "design":
            btn = QPushButton("按此结果调整并复核 →")
            btn.setObjectName("segment")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(self._load_into_check)
            holder = QWidget()
            row = QHBoxLayout(holder)
            row.setContentsMargins(0, 4, 0, 0)
            row.addWidget(btn)
            row.addStretch(1)
            self.result_body.addWidget(holder)

        self.sketch.set_data(res.leg, res.b)
        self.sketch.show()

        self._report_text = lattice.build_report(res)
        self.report_view.setPlainText(self._report_text)
        self.report_title.show()
        self.report_view.show()
        self.btn_copy.show()
        self.btn_copy.setText("复制计算书")

    def _load_into_check(self):
        res = self._result
        if res is None:
            return
        self.btn_check.setChecked(True)
        self.mode_stack.setCurrentIndex(1)
        idx = self.cb_leg.findText(res.leg.label)
        if idx >= 0:
            self.cb_leg.setCurrentIndex(idx)
        self.in_b.setValue(res.b)
        self._compute()

    def _copy_report(self):
        if not self._report_text:
            return
        QApplication.clipboard().setText(self._report_text)
        self.btn_copy.setText("已复制")
        QTimer.singleShot(1500, lambda: self.btn_copy.setText("复制计算书"))

    # -------------------------------------------------------------- 组件
    def _result_row(self, label: str, value: str, unit: str = "",
                    accent: bool = False) -> QWidget:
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

    def _check_row(self, name: str, detail: str, ok: bool) -> QWidget:
        w = QWidget()
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(10)

        name_lbl = QLabel(name)
        name_lbl.setObjectName("fieldLabel")
        name_lbl.setFixedWidth(76)
        detail_lbl = QLabel(detail)
        detail_lbl.setObjectName("checkDetail")
        status = QLabel("√ 满足" if ok else "× 不满足")
        status.setObjectName("conclusionOk" if ok else "conclusionBad")
        row.addWidget(name_lbl)
        row.addWidget(detail_lbl)
        row.addStretch(1)
        row.addWidget(status)
        return w
