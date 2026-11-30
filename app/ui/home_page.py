"""首页（开局界面）：桁架钢桥拼装动画 + 欢迎语。"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.ui.truss_widget import TrussAnimationWidget


class HomePage(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(48, 40, 48, 44)
        lay.setSpacing(10)
        lay.setAlignment(Qt.AlignCenter)

        title = QLabel("结构设计原理")
        title.setObjectName("homeTitle")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("钢筋混凝土与钢结构 · 构件承载力计算工具")
        subtitle.setObjectName("homeSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)

        self.truss = TrussAnimationWidget()

        replay = QPushButton("重播动画")
        replay.setObjectName("segment")
        replay.setCursor(Qt.PointingHandCursor)
        replay.setFixedWidth(120)
        replay.clicked.connect(self.truss.replay)

        hint = QLabel("从左侧选择要计算的构件，即可开始")
        hint.setObjectName("note")
        hint.setAlignment(Qt.AlignCenter)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        btn_row.addWidget(replay)
        btn_row.addStretch(1)

        lay.addStretch(1)
        lay.addWidget(title)
        lay.addWidget(subtitle)
        lay.addSpacing(10)
        lay.addWidget(self.truss, 1)
        lay.addLayout(btn_row)
        lay.addWidget(hint)
        lay.addStretch(1)
