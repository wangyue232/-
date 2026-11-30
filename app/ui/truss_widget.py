"""桁架钢桥「从碎散拼装成型」入场动画控件。

用 QPainter 逐帧绘制一座华伦式桁架桥：25 根杆件初始散落在画面四周，
在约 5 秒内按「下弦 → 竖杆 → 上弦 → 斜杆」的顺序飞向各自位置并旋转到位，
最终拼装成一座完整的桁架钢桥。
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PySide6.QtCore import QEasingCurve, QPointF, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from app.ui.theme import Palette

DESIGN_W = 700
DESIGN_H = 340


@dataclass
class Member:
    """一根杆件：最终位姿 + 拼装动画参数。"""

    x1: float
    y1: float
    x2: float
    y2: float
    width: float
    delay: float          # 该杆件开始拼装的时刻（占全程 0~1 比例）
    dur: float            # 该杆件自身动画时长（占全程 0~1 比例）

    cx: float = 0.0       # 最终中心
    cy: float = 0.0
    length: float = 0.0
    angle: float = 0.0    # 最终角度
    sx: float = 0.0       # 散落初始中心
    sy: float = 0.0
    sa: float = 0.0       # 散落初始角度


def _ease_out_cubic(x: float) -> float:
    return 1 - (1 - x) ** 3


class TrussAnimationWidget(QWidget):
    """桁架钢桥拼装动画。"""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setMinimumSize(460, 240)
        self._members = self._build_members()
        self._progress = 0.0
        self._played = False

        self._anim = QVariantAnimation(self)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setDuration(5000)
        self._anim.setEasingCurve(QEasingCurve.Type.Linear)
        self._anim.valueChanged.connect(self._on_value)

    # ------------------------------------------------------------- 构建
    def _build_members(self) -> list[Member]:
        rng = random.Random(42)
        n_panels = 6
        x0, span = 90.0, 540.0
        y_top, y_bot = 110.0, 230.0
        xs = [x0 + i * (span / n_panels) for i in range(n_panels + 1)]

        members: list[Member] = []

        def add(x1, y1, x2, y2, width, delay):
            members.append(Member(x1, y1, x2, y2, width, delay, 0.40))

        # 下弦（桥面先就位）
        for i in range(n_panels):
            add(xs[i], y_bot, xs[i + 1], y_bot, 7, 0.00 + i * 0.014)
        # 竖杆
        for i in range(n_panels + 1):
            add(xs[i], y_top, xs[i], y_bot, 5, 0.16 + i * 0.014)
        # 上弦
        for i in range(n_panels):
            add(xs[i], y_top, xs[i + 1], y_top, 7, 0.30 + i * 0.014)
        # 斜杆（华伦式交替）
        for i in range(n_panels):
            if i % 2 == 0:
                add(xs[i], y_top, xs[i + 1], y_bot, 5, 0.46 + i * 0.014)
            else:
                add(xs[i], y_bot, xs[i + 1], y_top, 5, 0.46 + i * 0.014)

        # 计算派生量 + 生成散落初始位姿
        for m in members:
            m.cx = (m.x1 + m.x2) / 2
            m.cy = (m.y1 + m.y2) / 2
            m.length = math.hypot(m.x2 - m.x1, m.y2 - m.y1)
            m.angle = math.atan2(m.y2 - m.y1, m.x2 - m.x1)

            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(150, 250)
            m.sx = DESIGN_W / 2 + r * math.cos(a)
            m.sy = DESIGN_H / 2 + r * math.sin(a)
            m.sa = rng.uniform(-math.pi, math.pi)

        return members

    # ------------------------------------------------------------- 动画
    def play(self):
        self._anim.start()

    def replay(self):
        self._progress = 0.0
        self._anim.stop()
        self._anim.start()
        self.update()

    def _on_value(self, v):
        self._progress = float(v)
        self.update()

    def showEvent(self, event):
        super().showEvent(event)
        if not self._played:
            self._played = True
            QTimer.singleShot(180, self.play)

    # ------------------------------------------------------------- 绘制
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        scale = min(w / DESIGN_W, h / DESIGN_H)
        painter.translate((w - DESIGN_W * scale) / 2, (h - DESIGN_H * scale) / 2)
        painter.scale(scale, scale)

        self._draw_ground(painter)
        for m in self._members:
            self._draw_member(painter, m)

        painter.end()

    def _draw_ground(self, p: QPainter):
        pen = QPen(QColor(*Palette.TRUSS_GROUND), 2)
        p.setPen(pen)
        p.drawLine(60, 248, 640, 248)

    def _draw_member(self, p: QPainter, m: Member):
        t = self._progress
        local = 0.0 if t <= m.delay else min(1.0, (t - m.delay) / m.dur)
        ease = _ease_out_cubic(local)

        cx = m.sx + (m.cx - m.sx) * ease
        cy = m.sy + (m.cy - m.sy) * ease
        ang = m.sa + (m.angle - m.sa) * ease
        alpha = 0.22 + 0.78 * ease

        body = QColor(*Palette.TRUSS_BODY)
        body.setAlphaF(alpha)
        joint = QColor(*Palette.TRUSS_JOINT)
        joint.setAlphaF(alpha)

        p.save()
        p.translate(cx, cy)
        p.rotate(math.degrees(ang))

        if Palette.TRUSS_GLOW > 0:
            glow = QColor(*Palette.TRUSS_BODY)
            glow.setAlphaF(min(1.0, alpha * Palette.TRUSS_GLOW))
            glow_pen = QPen(glow, m.width * 2.8)
            glow_pen.setCapStyle(Qt.RoundCap)
            p.setPen(glow_pen)
            p.drawLine(QPointF(-m.length / 2, 0), QPointF(m.length / 2, 0))

        pen = QPen(body, m.width)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.drawLine(QPointF(-m.length / 2, 0), QPointF(m.length / 2, 0))

        r = m.width * 0.6
        p.setPen(Qt.NoPen)
        p.setBrush(joint)
        p.drawEllipse(QPointF(-m.length / 2, 0), r, r)
        p.drawEllipse(QPointF(m.length / 2, 0), r, r)

        p.restore()
