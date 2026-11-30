"""双肢格构柱截面示意图。"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

from app.sections import ChannelSection
from app.ui.theme import Palette


class LatticeSketch(QWidget):
    """绘制两槽钢腹板朝外的双肢截面，并标注肢件间距 b。"""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._leg: ChannelSection | None = None
        self._b: float = 0.0
        self.setMinimumSize(210, 180)
        self.setFixedWidth(225)

    def set_data(self, leg: ChannelSection, b: float):
        self._leg = leg
        self._b = b
        self.update()

    # ------------------------------------------------------------------ 绘制
    def paintEvent(self, event):  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        if Palette.IS_AR:
            self._draw_grid(painter)

        if self._leg is None or self._b <= 0:
            self._draw_empty(painter)
            return

        leg = self._leg
        w, h = self.width(), self.height()
        left, right = 20, 20
        top, bottom = 24, 46

        # 截面尺寸（mm）→ 屏幕坐标
        scale = min((w - left - right) / self._b, (h - top - bottom) / leg.h)
        W = self._b * scale
        H = leg.h * scale
        cx, cy = w / 2.0, top + (h - top - bottom) / 2.0
        x0, x1 = cx - W / 2.0, cx + W / 2.0
        y0, y1 = cy - H / 2.0, cy + H / 2.0

        thickness = max(2.0, leg.tw * scale)
        flange_w = leg.bf * scale
        flange_t = max(2.0, leg.tf * scale)

        # 中心线
        pen = QPen(QColor(Palette.SKETCH_AXIS), 1.0, Qt.DashDotLine)
        painter.setPen(pen)
        painter.drawLine(QPointF(x0 - 12, cy), QPointF(x1 + 12, cy))
        painter.drawLine(QPointF(cx, y0 - 10), QPointF(cx, y1 + 10))
        painter.setPen(QColor(Palette.SKETCH_TEXT))
        font = QFont(self.font())
        font.setPointSize(8)
        painter.setFont(font)
        painter.drawText(QPointF(x1 + 14, cy - 4), "x")
        painter.drawText(QPointF(cx + 4, y0 - 12), "y")

        # 肢件
        left_path = self._channel(x0, y0, y1, thickness, flange_w, flange_t)
        right_path = self._channel(x1, y0, y1, -thickness, -flange_w, flange_t)

        if Palette.SKETCH_GLOW > 0:
            glow = QColor(Palette.SKETCH_STROKE)
            glow.setAlphaF(min(1.0, Palette.SKETCH_GLOW))
            glow_pen = QPen(glow, 5.0)
            painter.setPen(glow_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(left_path)
            painter.drawPath(right_path)

        pen = QPen(QColor(Palette.SKETCH_STROKE), 1.4)
        painter.setPen(pen)
        painter.setBrush(QColor(Palette.SKETCH_FILL))
        painter.drawPath(left_path)
        painter.drawPath(right_path)

        # 肢件型号
        painter.setPen(QColor(Palette.SKETCH_TEXT))
        font.setPointSize(8)
        painter.setFont(font)
        painter.drawText(QRectF(0, 2, w, top - 8), Qt.AlignHCenter | Qt.AlignVCenter,
                         f"2 × {leg.name}")

        # 间距 b 尺寸线
        dim_y = y1 + 24
        pen = QPen(QColor(Palette.SKETCH_AXIS), 1.0)
        painter.setPen(pen)
        painter.drawLine(QPointF(x0, dim_y), QPointF(x1, dim_y))
        for px in (x0, x1):
            painter.drawLine(QPointF(px, dim_y - 4), QPointF(px, dim_y + 4))
        painter.setPen(QColor(Palette.SKETCH_TEXT))
        painter.drawText(QRectF(0, dim_y + 3, w, 18), Qt.AlignHCenter | Qt.AlignTop,
                         f"b = {self._b:.0f} mm")

    def _draw_grid(self, p: QPainter):
        w, h = self.width(), self.height()
        glow = QRadialGradient(QPointF(w / 2, h * 0.45), max(w, h) * 0.7)
        glow.setColorAt(0.0, QColor(0, 229, 255, 16))
        glow.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.fillRect(QRectF(0, 0, w, h), glow)
        p.setPen(QPen(QColor(0, 229, 255, 10), 1))
        for x in range(0, w, 16):
            p.drawLine(x, 0, x, h)
        for y in range(0, h, 16):
            p.drawLine(0, y, w, y)

    @staticmethod
    def _channel(x_outer: float, y0: float, y1: float, thickness: float,
                 flange_w: float, flange_t: float) -> QPainterPath:
        """一个槽钢的轮廓；腹板位于外侧（x_outer），翼缘朝内。"""
        path = QPainterPath()
        x_web_in = x_outer + thickness
        x_flange_end = x_outer + flange_w
        path.moveTo(x_outer, y0)
        path.lineTo(x_flange_end, y0)
        path.lineTo(x_flange_end, y0 + flange_t)
        path.lineTo(x_web_in, y0 + flange_t)
        path.lineTo(x_web_in, y1 - flange_t)
        path.lineTo(x_flange_end, y1 - flange_t)
        path.lineTo(x_flange_end, y1)
        path.lineTo(x_outer, y1)
        path.closeSubpath()
        return path

    def _draw_empty(self, painter: QPainter):
        painter.setPen(QColor(Palette.SKETCH_TEXT))
        font = QFont(self.font())
        font.setPointSize(9)
        painter.setFont(font)
        painter.drawText(self.rect(), Qt.AlignCenter, "截面示意图")
