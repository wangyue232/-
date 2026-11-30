"""界面基础组件：卡片、阴影、表单等苹果风格构建工具。"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QDoubleSpinBox,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from app.ui import theme


def add_shadow(widget: QWidget, blur: int = 28, dy: int = 6, alpha: float = 0.06):
    """给控件添加柔和投影。"""
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setOffset(0, dy)
    effect.setColor(QColor(0, 0, 0, int(alpha * 255)))
    widget.setGraphicsEffect(effect)
    return effect


def make_card(parent: QWidget | None = None) -> QFrame:
    """创建一张白色圆角卡片（带投影）。"""
    card = QFrame(parent)
    card.setObjectName("card")
    add_shadow(card)
    return card


def vlayout(margins=(22, 22, 22, 22), spacing=14) -> QVBoxLayout:
    lay = QVBoxLayout()
    lay.setContentsMargins(*margins)
    lay.setSpacing(spacing)
    return lay


def number_input(value: float = 0.0, minimum: float = 0.0, maximum: float = 1e9,
                 decimals: int = 0, suffix: str = "", width: int = 190) -> QDoubleSpinBox:
    """创建一个苹果风格的数值输入框（无步进按钮、右对齐、带单位）。"""
    box = QDoubleSpinBox()
    box.setButtonSymbols(QAbstractSpinBox.NoButtons)
    box.setDecimals(decimals)
    box.setRange(minimum, maximum)
    box.setValue(value)
    box.setAlignment(Qt.AlignRight)
    box.setFixedWidth(width)
    box.setSingleStep(1.0)
    if suffix:
        box.setSuffix(" " + suffix)
    return box


def form_rows(rows: list[tuple[str, QWidget]], parent: QWidget | None = None) -> QWidget:
    """把 (标签文字, 输入控件) 列表渲染成两列表单（标签左、输入右）。"""
    w = QWidget(parent)
    grid = QGridLayout(w)
    grid.setContentsMargins(0, 0, 0, 0)
    grid.setHorizontalSpacing(16)
    grid.setVerticalSpacing(12)
    grid.setColumnStretch(0, 0)
    grid.setColumnStretch(1, 1)
    for i, (text, widget) in enumerate(rows):
        lbl = QLabel(text)
        lbl.setObjectName("fieldLabel")
        grid.addWidget(lbl, i, 0, Qt.AlignLeft | Qt.AlignVCenter)
        grid.addWidget(widget, i, 1, Qt.AlignRight)
    return w


def section_title(text: str, parent: QWidget | None = None) -> QLabel:
    """卡片内的小标题。"""
    lbl = QLabel(text, parent)
    lbl.setObjectName("cardTitle")
    return lbl


def combo_box(items: list[str], current: int = 0, width: int = 190):
    """苹果风格下拉框。"""
    from PySide6.QtWidgets import QComboBox
    box = QComboBox()
    box.addItems(items)
    box.setCurrentIndex(current)
    box.setFixedWidth(width)
    return box
