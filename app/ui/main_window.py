"""主窗口：苹果风格侧边栏导航 + 内容区。"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app import APP_NAME, __version__
from app.ui import theme
from app.ui.flexure_page import FlexurePage

# (显示文字, 页面 key, 是否分组标题)；key 为 None 且非标题时显示占位页
NAV_ITEMS = [
    ("钢筋混凝土", None, True),
    ("受弯构件 · 正截面", "flexure", False),
    ("受压构件", None, False),
    ("受拉 / 受扭构件", None, False),
    ("钢结构", None, True),
    ("轴心受力构件", None, False),
    ("受弯构件（梁）", None, False),
    ("压弯构件", None, False),
]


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
        self.resize(1040, 720)
        self.setMinimumSize(900, 600)

        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # 侧边栏
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        side_lay = QVBoxLayout(sidebar)
        side_lay.setContentsMargins(20, 26, 20, 20)
        side_lay.setSpacing(0)

        title = QLabel("结构设计原理")
        title.setObjectName("appTitle")
        subtitle = QLabel("构件计算工具")
        subtitle.setObjectName("appSubtitle")
        side_lay.addWidget(title)
        side_lay.addWidget(subtitle)
        side_lay.addSpacing(26)

        self.nav = QListWidget()
        self.nav.setObjectName("navList")
        self.nav.setCursor(Qt.PointingHandCursor)
        for text, key, is_header in NAV_ITEMS:
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, key)
            if is_header:
                item.setFlags(Qt.NoItemFlags)
                item.setForeground(QColor(theme.Palette.TEXT_TERT))
            self.nav.addItem(item)
        self.nav.currentRowChanged.connect(self._on_nav)
        side_lay.addWidget(self.nav, 1)

        version = QLabel(f"v{__version__}")
        version.setObjectName("appSubtitle")
        side_lay.addWidget(version)

        root.addWidget(sidebar)

        # 内容区
        self.stack = QStackedWidget()
        self.page_flexure = FlexurePage()
        self.page_placeholder = PlaceholderPage()
        self.stack.addWidget(self.page_flexure)
        self.stack.addWidget(self.page_placeholder)
        root.addWidget(self.stack, 1)

        self.setCentralWidget(central)
        self.nav.setCurrentRow(1)  # 默认选中「受弯构件 · 正截面」

    def _on_nav(self, row: int):
        item = self.nav.item(row)
        if item is None:
            return
        key = item.data(Qt.UserRole)
        if key == "flexure":
            self.stack.setCurrentWidget(self.page_flexure)
        else:
            self.page_placeholder.set_name(item.text())
            self.stack.setCurrentWidget(self.page_placeholder)
