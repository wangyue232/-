"""主窗口：首页 + 树形可展开侧边栏导航 + 主题切换。"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app import APP_NAME, __version__
from app.ui import theme
from app.ui.flexure_page import FlexurePage
from app.ui.home_page import HomePage
from app.ui.hud_background import HudBackground
from app.ui.lattice_page import LatticePage

# (显示文字, 页面 key, 子节点列表)；key 为 None 时表示分组或「待开发」占位
NAV = [
    ("首页", "home", None),
    ("钢筋混凝土", None, [
        ("受弯构件 · 正截面", "flexure", None),
        ("受压构件", None, None),
        ("受拉 / 受扭构件", None, None),
    ]),
    ("钢结构", None, [
        ("轴心受压 · 双肢格构柱", "lattice", None),
        ("受弯构件（梁）", None, None),
        ("压弯构件", None, None),
    ]),
]


class OnlineDot(QWidget):
    """侧边栏状态灯。"""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedSize(12, 12)

    def paintEvent(self, event):  # noqa: N802
        if not theme.is_ar():
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        dot = QColor(theme.Palette.GREEN)
        halo = QColor(dot)
        halo.setAlpha(60)
        p.setPen(Qt.NoPen)
        p.setBrush(halo)
        p.drawEllipse(0, 0, 12, 12)
        p.setBrush(dot)
        p.drawEllipse(4, 4, 4, 4)
        p.end()


class PlaceholderPage(QWidget):
    """「开发中」占位页。"""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignCenter)
        lay.setSpacing(10)

        self.title = QLabel()
        self.title.setObjectName("placeholderTitle")
        self.title.setAlignment(Qt.AlignCenter)

        self.desc = QLabel("该计算模块正在开发中，将在后续版本陆续加入。")
        self.desc.setObjectName("placeholderText")
        self.desc.setAlignment(Qt.AlignCenter)

        lay.addWidget(self.title)
        lay.addWidget(self.desc)

    def set_name(self, name: str):
        self.title.setText(name)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1160, 780)
        self.setMinimumSize(900, 600)

        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ---------------- 侧边栏 ----------------
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        side_lay = QVBoxLayout(sidebar)
        side_lay.setContentsMargins(20, 26, 14, 16)
        side_lay.setSpacing(0)

        title = QLabel("结构设计原理")
        title.setObjectName("appTitle")
        subtitle = QLabel("构件计算工具 · STRUCTURAL DESIGN")
        subtitle.setObjectName("appSubtitle")
        side_lay.addWidget(title)
        side_lay.addWidget(subtitle)
        side_lay.addSpacing(20)

        self.nav = QTreeWidget()
        self.nav.setObjectName("navTree")
        self.nav.setHeaderHidden(True)
        self.nav.setRootIsDecorated(True)
        self.nav.setIndentation(18)
        self.nav.setAnimated(True)
        self.nav.setExpandsOnDoubleClick(False)
        self.nav.setCursor(Qt.PointingHandCursor)
        self._home_item = None
        self._build_nav()
        self.nav.itemClicked.connect(self._on_item)
        side_lay.addWidget(self.nav, 1)

        # 状态灯
        self.status_row = QWidget()
        status_lay = QHBoxLayout(self.status_row)
        status_lay.setContentsMargins(4, 0, 0, 0)
        status_lay.setSpacing(8)
        self.dot = OnlineDot()
        status_label = QLabel("SYSTEM ONLINE")
        status_label.setObjectName("hudStatus")
        status_lay.addWidget(self.dot)
        status_lay.addWidget(status_label)
        status_lay.addStretch(1)
        side_lay.addWidget(self.status_row)
        side_lay.addSpacing(8)

        # 主题切换
        self.btn_theme = QPushButton()
        self.btn_theme.setObjectName("themeToggle")
        self.btn_theme.setCursor(Qt.PointingHandCursor)
        self.btn_theme.setToolTip("点击切换经典 / 全息界面主题")
        self.btn_theme.clicked.connect(self._toggle_theme)
        side_lay.addWidget(self.btn_theme)

        version = QLabel(f"v{__version__}  ·  LATTICE MODULE")
        version.setObjectName("appSubtitle")
        side_lay.addWidget(version)

        root.addWidget(sidebar)

        # ---------------- 内容区 ----------------
        self.stack = QStackedWidget()
        self.page_home = HomePage()
        self.page_flexure = FlexurePage()
        self.page_lattice = LatticePage()
        self.page_placeholder = PlaceholderPage()
        for p in (self.page_home, self.page_flexure, self.page_lattice,
                  self.page_placeholder):
            self.stack.addWidget(p)

        self.hud = HudBackground()
        hud_lay = QVBoxLayout(self.hud)
        hud_lay.setContentsMargins(0, 0, 0, 0)
        hud_lay.setSpacing(0)
        hud_lay.addWidget(self.stack)
        root.addWidget(self.hud, 1)

        self.setCentralWidget(central)
        self.nav.setCurrentItem(self._home_item)  # 默认进入首页
        self._sync_theme()

    # ------------------------------------------------------------- 导航
    def _build_nav(self):
        for text, key, children in NAV:
            item = QTreeWidgetItem([text])
            item.setData(0, Qt.UserRole, key)
            if children:
                font = item.font(0)
                font.setBold(True)
                item.setFont(0, font)
                for ctext, ckey, _ in children:
                    child = QTreeWidgetItem([ctext])
                    child.setData(0, Qt.UserRole, ckey)
                    item.addChild(child)
            if key == "home":
                self._home_item = item
            self.nav.addTopLevelItem(item)
        self.nav.expandAll()

    def _on_item(self, item: QTreeWidgetItem, column: int):
        if item.childCount() > 0:
            # 分组节点：单击展开 / 折叠，不切换页面
            item.setExpanded(not item.isExpanded())
            return
        key = item.data(0, Qt.UserRole)
        if key == "home":
            self.stack.setCurrentWidget(self.page_home)
        elif key == "flexure":
            self.stack.setCurrentWidget(self.page_flexure)
        elif key == "lattice":
            self.stack.setCurrentWidget(self.page_lattice)
        else:
            self.page_placeholder.set_name(item.text(0))
            self.stack.setCurrentWidget(self.page_placeholder)

    # ------------------------------------------------------------- 主题
    def _toggle_theme(self):
        theme.apply_theme(theme.CLASSIC if theme.is_ar() else theme.AR)
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(theme.qss())
        self._sync_theme()

    def _sync_theme(self):
        ar = theme.is_ar()
        self.btn_theme.setText("切换为经典界面" if ar else "切换为全息界面")
        self.status_row.setVisible(ar)
        self.hud.set_active(ar)

        # 卡片投影 / 主按钮辉光
        shadow = QColor(*theme.Palette.SHADOW)
        for card in self.findChildren(QFrame):
            if card.objectName() != "card":
                continue
            effect = card.graphicsEffect()
            if isinstance(effect, QGraphicsDropShadowEffect):
                effect.setColor(shadow)
                effect.setBlurRadius(theme.Palette.SHADOW_BLUR)
                effect.setOffset(0, theme.Palette.SHADOW_DY)

        for btn in self.findChildren(QPushButton):
            if btn.objectName() != "primary":
                continue
            if ar:
                effect = btn.graphicsEffect()
                if not isinstance(effect, QGraphicsDropShadowEffect):
                    effect = QGraphicsDropShadowEffect(btn)
                    effect.setOffset(0, 0)
                    btn.setGraphicsEffect(effect)
                effect.setBlurRadius(30)
                effect.setColor(QColor(0, 229, 255, 120))
            else:
                btn.setGraphicsEffect(None)

        for widget in self.findChildren(QWidget):
            widget.update()
