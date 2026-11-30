"""全息（AR/HUD）内容区背景：网格、辉光、扫描线与四角准星。"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPen,
    QRadialGradient,
)
from PySide6.QtWidgets import QWidget


class HudBackground(QWidget):
    """AR 主题下绘制科技感背景；经典主题下保持透明。"""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._active = False
        self._phase = 0
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._tick)

    def set_active(self, active: bool):
        self._active = active
        if active:
            self._timer.start()
        else:
            self._timer.stop()
        self.update()

    def _scan_y(self) -> float:
        return self._phase / 1200.0 * (self.height() + 160) - 80

    def _tick(self):
        old_y = self._scan_y()
        self._phase = (self._phase + 12) % 1200
        new_y = self._scan_y()
        top = int(min(old_y, new_y)) - 70
        height = int(abs(new_y - old_y)) + 140
        self.update(0, top, self.width(), height)

    # ------------------------------------------------------------------ 绘制
    def paintEvent(self, event):  # noqa: N802
        if not self._active:
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        rect = QRectF(0, 0, w, h)

        # 底色
        base = QLinearGradient(0, 0, 0, h)
        base.setColorAt(0.0, QColor("#081422"))
        base.setColorAt(0.55, QColor("#050B14"))
        base.setColorAt(1.0, QColor("#03060B"))
        p.fillRect(rect, base)

        # 顶部辉光
        glow = QRadialGradient(QPointF(w * 0.38, -h * 0.05), w * 0.85)
        glow.setColorAt(0.0, QColor(0, 190, 255, 34))
        glow.setColorAt(0.55, QColor(0, 120, 220, 12))
        glow.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.fillRect(rect, glow)

        # 网格
        spacing = 46
        p.setPen(QPen(QColor(0, 210, 255, 10), 1))
        x = 0
        i = 0
        while x <= w:
            p.drawLine(x, 0, x, h)
            x += spacing
            i += 1
        y = 0
        while y <= h:
            p.drawLine(0, y, w, y)
            y += spacing
        p.setPen(QPen(QColor(0, 210, 255, 18), 1))
        for x in range(0, w + 1, spacing * 4):
            p.drawLine(x, 0, x, h)
        for y in range(0, h + 1, spacing * 4):
            p.drawLine(0, y, w, y)

        # 扫描线
        scan_y = self._scan_y()
        band = QLinearGradient(0, scan_y - 60, 0, scan_y + 60)
        band.setColorAt(0.0, QColor(0, 229, 255, 0))
        band.setColorAt(0.5, QColor(0, 229, 255, 20))
        band.setColorAt(1.0, QColor(0, 229, 255, 0))
        p.fillRect(QRectF(0, scan_y - 60, w, 120), band)
        p.setPen(QPen(QColor(120, 245, 255, 46), 1))
        p.drawLine(QPointF(0, scan_y), QPointF(w, scan_y))

        # 暗角
        vignette = QRadialGradient(QPointF(w / 2, h / 2), max(w, h) * 0.78)
        vignette.setColorAt(0.0, QColor(0, 0, 0, 0))
        vignette.setColorAt(0.62, QColor(0, 0, 0, 0))
        vignette.setColorAt(1.0, QColor(0, 0, 0, 120))
        p.fillRect(rect, vignette)

        # 四角准星
        pen = QPen(QColor(0, 229, 255, 120), 1.4)
        p.setPen(pen)
        inset, ln = 14, 26
        corners = [
            (inset, inset, 1, 1),
            (w - inset, inset, -1, 1),
            (inset, h - inset, 1, -1),
            (w - inset, h - inset, -1, -1),
        ]
        for cx, cy, sx, sy in corners:
            p.drawLine(QPointF(cx, cy), QPointF(cx + sx * ln, cy))
            p.drawLine(QPointF(cx, cy), QPointF(cx, cy + sy * ln))

        # 顶部状态文字
        p.setPen(QColor(0, 229, 255, 120))
        font = QFont("Consolas")
        font.setPointSize(7)
        font.setLetterSpacing(QFont.AbsoluteSpacing, 1.2)
        p.setFont(font)
        p.drawText(QRectF(22, 7, w - 44, 16), Qt.AlignLeft | Qt.AlignVCenter,
                   "// AUGMENTED STRUCTURAL ANALYSIS")
        p.drawText(QRectF(22, 7, w - 44, 16), Qt.AlignRight | Qt.AlignVCenter,
                   "SYS // ONLINE")
        p.end()
