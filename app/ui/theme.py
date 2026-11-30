"""主题与全局样式。

提供两套界面主题：
- classic：浅色苹果风格（原有界面）；
- ar：深色全息 / 增强现实（HUD）风格。

通过 ``apply_theme()`` 切换主题，``qss()`` 返回当前主题的样式表。
"""

from __future__ import annotations

CLASSIC = "classic"
AR = "ar"
DEFAULT_THEME = AR


class Palette:
    """当前主题调色板（由 apply_theme 动态更新）。"""

    # 基础色
    BG = "#F5F5F7"
    SIDEBAR = "#FBFBFD"
    CARD = "#FFFFFF"
    TEXT = "#1D1D1F"
    TEXT_SEC = "#6E6E73"
    TEXT_TERT = "#86868B"
    BORDER = "#E5E5EA"
    ACCENT = "#0071E3"
    ACCENT_HOVER = "#0077ED"
    ACCENT_PRESSED = "#0060C9"
    SELECT_BG = "#E8F1FD"
    GREEN = "#34C759"
    ORANGE = "#FF9500"
    RED = "#FF3B30"

    # 自绘控件 / 主题标志
    IS_AR = False
    COMBO_ARROW = "#86868B"
    SKETCH_FILL = "#E8F1FD"
    SKETCH_STROKE = "#0071E3"
    SKETCH_AXIS = "#C7C7CC"
    SKETCH_TEXT = "#6E6E73"
    SKETCH_GLOW = 0.0
    TRUSS_BODY = (72, 86, 104)
    TRUSS_JOINT = (158, 176, 194)
    TRUSS_GROUND = (0, 0, 0, 22)
    TRUSS_GLOW = 0.0
    SHADOW = (0, 0, 0, 15)
    SHADOW_BLUR = 28
    SHADOW_DY = 6
    GLOW = "#00E5FF"


_THEMES = {
    CLASSIC: {
        "BG": "#F5F5F7",
        "SIDEBAR": "#FBFBFD",
        "CARD": "#FFFFFF",
        "TEXT": "#1D1D1F",
        "TEXT_SEC": "#6E6E73",
        "TEXT_TERT": "#86868B",
        "BORDER": "#E5E5EA",
        "ACCENT": "#0071E3",
        "ACCENT_HOVER": "#0077ED",
        "ACCENT_PRESSED": "#0060C9",
        "SELECT_BG": "#E8F1FD",
        "GREEN": "#34C759",
        "ORANGE": "#FF9500",
        "RED": "#FF3B30",
        "IS_AR": False,
        "COMBO_ARROW": "#86868B",
        "SKETCH_FILL": "#E8F1FD",
        "SKETCH_STROKE": "#0071E3",
        "SKETCH_AXIS": "#C7C7CC",
        "SKETCH_TEXT": "#6E6E73",
        "SKETCH_GLOW": 0.0,
        "TRUSS_BODY": (72, 86, 104),
        "TRUSS_JOINT": (158, 176, 194),
        "TRUSS_GROUND": (0, 0, 0, 22),
        "TRUSS_GLOW": 0.0,
        "SHADOW": (0, 0, 0, 15),
        "SHADOW_BLUR": 28,
        "SHADOW_DY": 6,
        "GLOW": "#00E5FF",
    },
    AR: {
        "BG": "#04070D",
        "SIDEBAR": "#060D18",
        "CARD": "#0A1626",
        "TEXT": "#DDF6FF",
        "TEXT_SEC": "#8EB6CC",
        "TEXT_TERT": "#587B91",
        "BORDER": "#123A4D",
        "ACCENT": "#00E5FF",
        "ACCENT_HOVER": "#3BEEFF",
        "ACCENT_PRESSED": "#00B6CC",
        "SELECT_BG": "#0A2A3A",
        "GREEN": "#3BFF9A",
        "ORANGE": "#FFB020",
        "RED": "#FF4D6D",
        "IS_AR": True,
        "COMBO_ARROW": "#4FE0FF",
        "SKETCH_FILL": "#0B2638",
        "SKETCH_STROKE": "#00E5FF",
        "SKETCH_AXIS": "#2C6A80",
        "SKETCH_TEXT": "#6FA6C0",
        "SKETCH_GLOW": 0.55,
        "TRUSS_BODY": (0, 176, 214),
        "TRUSS_JOINT": (170, 250, 255),
        "TRUSS_GROUND": (0, 229, 255, 45),
        "TRUSS_GLOW": 0.35,
        "SHADOW": (0, 229, 255, 28),
        "SHADOW_BLUR": 40,
        "SHADOW_DY": 0,
        "GLOW": "#00E5FF",
    },
}

_CURRENT = DEFAULT_THEME


# 苹果系统字体栈（Windows 上回退到 Segoe UI / 微软雅黑）
FONT = '"Segoe UI", "Microsoft YaHei UI", "PingFang SC", "SF Pro Text", sans-serif'


def apply_theme(name: str):
    """切换当前主题（更新 Palette 上的全部颜色）。"""
    global _CURRENT
    if name not in _THEMES:
        name = CLASSIC
    _CURRENT = name
    for key, value in _THEMES[name].items():
        setattr(Palette, key, value)


def current_theme() -> str:
    return _CURRENT


def is_ar() -> bool:
    return _CURRENT == AR


def qss() -> str:
    """返回当前主题的应用级样式表。"""
    return _ar_qss() if is_ar() else _classic_qss()


# ---------------------------------------------------------------------------
# 经典（苹果）主题
# ---------------------------------------------------------------------------
def _classic_qss() -> str:
    p = Palette
    return f"""
QWidget {{
    font-family: {FONT};
    font-size: 14px;
    color: {p.TEXT};
}}
QMainWindow {{
    background: {p.BG};
}}

/* ---------------- 侧边栏 ---------------- */
QFrame#sidebar {{
    background: {p.SIDEBAR};
    border-right: 1px solid {p.BORDER};
}}
QLabel#appTitle {{
    font-size: 17px;
    font-weight: 700;
    color: {p.TEXT};
}}
QLabel#appSubtitle {{
    font-size: 12px;
    color: {p.TEXT_SEC};
}}
QLabel#groupLabel {{
    font-size: 12px;
    font-weight: 600;
    color: {p.TEXT_TERT};
    padding-left: 12px;
}}

/* ---------------- 导航列表 ---------------- */
QListWidget#navList {{
    background: transparent;
    border: none;
    outline: none;
}}
QListWidget#navList::item {{
    height: 40px;
    border-radius: 8px;
    margin: 2px 10px;
    padding-left: 12px;
    color: {p.TEXT};
}}
QListWidget#navList::item:hover {{
    background: rgba(0, 0, 0, 0.045);
}}
QListWidget#navList::item:selected {{
    background: {p.SELECT_BG};
    color: {p.ACCENT};
    font-weight: 600;
}}

/* ---------------- 树形导航（可展开分组） ---------------- */
QTreeWidget#navTree {{
    background: transparent;
    border: none;
    outline: none;
    show-decoration-selected: 0;
}}
QTreeWidget#navTree::item {{
    height: 38px;
    border-radius: 8px;
    margin: 1px 6px;
    padding-left: 2px;
    color: {p.TEXT};
}}
QTreeWidget#navTree::item:hover {{
    background: rgba(0, 0, 0, 0.045);
}}
QTreeWidget#navTree::item:selected {{
    background: {p.SELECT_BG};
    color: {p.ACCENT};
    font-weight: 600;
}}
QTreeWidget#navTree::branch {{
    background: transparent;
}}

/* ---------------- 卡片 ---------------- */
QFrame#card {{
    background: {p.CARD};
    border-radius: 14px;
}}
QFrame#divider {{
    background: {p.BORDER};
    max-height: 1px;
    border: none;
}}

/* ---------------- 标题 ---------------- */
QLabel#homeTitle {{
    font-size: 34px;
    font-weight: 800;
    color: {p.TEXT};
}}
QLabel#homeSubtitle {{
    font-size: 15px;
    color: {p.TEXT_SEC};
}}
QLabel#pageTitle {{
    font-size: 26px;
    font-weight: 700;
    color: {p.TEXT};
}}
QLabel#pageSubtitle {{
    font-size: 14px;
    color: {p.TEXT_SEC};
}}
QLabel#cardTitle {{
    font-size: 15px;
    font-weight: 600;
    color: {p.TEXT};
}}
QLabel#fieldLabel {{
    font-size: 13px;
    color: {p.TEXT_SEC};
}}

/* ---------------- 输入控件 ---------------- */
QLineEdit, QComboBox, QDoubleSpinBox {{
    background: {p.CARD};
    border: 1px solid {p.BORDER};
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 14px;
    selection-background-color: {p.ACCENT};
    selection-color: white;
}}
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid {p.ACCENT};
}}
QLineEdit:disabled, QDoubleSpinBox:disabled, QComboBox:disabled {{
    background: #F0F0F2;
    color: {p.TEXT_TERT};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background: {p.CARD};
    border: 1px solid {p.BORDER};
    border-radius: 8px;
    selection-background-color: {p.SELECT_BG};
    selection-color: {p.ACCENT};
    outline: none;
}}
/* 数值输入框：保留步进按钮但用样式隐藏（NoButtons 会使编辑区宽度坍缩） */
QDoubleSpinBox {{
    padding: 0px;
}}
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
    width: 0px;
    height: 0px;
    border: none;
}}
QDoubleSpinBox QLineEdit {{
    border: none;
    background: transparent;
    border-radius: 0px;
    padding: 0px 10px;
}}
QDoubleSpinBox QLineEdit:focus {{
    border: none;
}}

/* ---------------- 主按钮 ---------------- */
QPushButton#primary {{
    background: {p.ACCENT};
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 28px;
    font-size: 15px;
    font-weight: 600;
}}
QPushButton#primary:hover {{
    background: {p.ACCENT_HOVER};
}}
QPushButton#primary:pressed {{
    background: {p.ACCENT_PRESSED};
}}
QPushButton#primary:disabled {{
    background: #B8D4F5;
}}

/* ---------------- 分段按钮（模式切换） ---------------- */
QPushButton#segment {{
    background: #EFEFF1;
    color: {p.TEXT};
    border: none;
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 14px;
    font-weight: 500;
}}
QPushButton#segment:hover {{
    background: #E4E4E8;
}}
QPushButton#segment:checked {{
    background: {p.ACCENT};
    color: white;
    font-weight: 600;
}}

/* ---------------- 主题切换按钮 ---------------- */
QPushButton#themeToggle {{
    background: #EFEFF1;
    color: {p.TEXT_SEC};
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12px;
    text-align: left;
}}
QPushButton#themeToggle:hover {{
    background: #E4E4E8;
    color: {p.TEXT};
}}

/* ---------------- 结果展示 ---------------- */
QLabel#resultLabel {{
    font-size: 13px;
    color: {p.TEXT_SEC};
}}
QLabel#resultValue {{
    font-size: 20px;
    font-weight: 700;
    color: {p.TEXT};
}}
QLabel#resultValueAccent {{
    font-size: 22px;
    font-weight: 700;
    color: {p.ACCENT};
}}
QLabel#resultUnit {{
    font-size: 13px;
    color: {p.TEXT_TERT};
}}
QLabel#note {{
    font-size: 13px;
    color: {p.TEXT_SEC};
}}
QLabel#checkDetail {{
    font-size: 13px;
    color: {p.TEXT};
}}
QLabel#conclusionOk {{
    font-size: 14px;
    font-weight: 700;
    color: {p.GREEN};
}}
QLabel#conclusionBad {{
    font-size: 14px;
    font-weight: 700;
    color: {p.RED};
}}
QLabel#conclusionWarn {{
    font-size: 14px;
    font-weight: 700;
    color: {p.ORANGE};
}}

/* ---------------- 计算书 ---------------- */
QPlainTextEdit#report {{
    background: #FBFBFD;
    border: 1px solid {p.BORDER};
    border-radius: 10px;
    padding: 12px 14px;
    color: {p.TEXT};
    selection-background-color: {p.ACCENT};
    selection-color: white;
}}

/* ---------------- 占位页 ---------------- */
QLabel#placeholderTitle {{
    font-size: 22px;
    font-weight: 700;
    color: {p.TEXT};
}}
QLabel#placeholderText {{
    font-size: 14px;
    color: {p.TEXT_SEC};
}}

/* ---------------- 滚动区 ---------------- */
QScrollArea, QScrollArea > QWidget > QWidget {{
    background: transparent;
    border: none;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: rgba(0, 0, 0, 0.18);
    border-radius: 5px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: rgba(0, 0, 0, 0.30);
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
}}
"""


# ---------------------------------------------------------------------------
# 全息 / AR 主题
# ---------------------------------------------------------------------------
def _ar_qss() -> str:
    return f"""
QWidget {{
    font-family: {FONT};
    font-size: 14px;
    color: {Palette.TEXT};
}}
QMainWindow {{
    background: #04070D;
}}
QToolTip {{
    background: #08192A;
    color: #BDF3FF;
    border: 1px solid rgba(0, 229, 255, 110);
    padding: 5px 8px;
}}

/* ---------------- 侧边栏 ---------------- */
QFrame#sidebar {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #050A12, stop:1 #071120);
    border-right: 1px solid rgba(0, 229, 255, 38);
}}
QLabel#appTitle {{
    font-size: 17px;
    font-weight: 700;
    color: #EAFDFF;
}}
QLabel#appSubtitle {{
    font-size: 12px;
    color: #5E8299;
}}
QLabel#groupLabel {{
    font-size: 12px;
    font-weight: 600;
    color: #4A6A7E;
    padding-left: 12px;
}}
QLabel#hudStatus {{
    font-size: 10px;
    color: #4FE0FF;
    letter-spacing: 1px;
}}

/* ---------------- 树形导航 ---------------- */
QTreeWidget#navTree {{
    background: transparent;
    border: none;
    outline: none;
    show-decoration-selected: 0;
}}
QTreeWidget#navTree::item {{
    height: 38px;
    border-radius: 6px;
    margin: 1px 6px;
    padding-left: 2px;
    color: #A9CCDE;
}}
QTreeWidget#navTree::item:hover {{
    background: rgba(0, 229, 255, 18);
    color: #E6FBFF;
}}
QTreeWidget#navTree::item:selected {{
    background: rgba(0, 229, 255, 30);
    color: #EAFDFF;
    font-weight: 600;
}}
QTreeWidget#navTree::branch {{
    background: transparent;
}}

/* ---------------- 卡片 ---------------- */
QFrame#card {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 rgba(11, 26, 45, 242),
                                stop:1 rgba(6, 15, 28, 242));
    border: 1px solid rgba(0, 229, 255, 38);
    border-radius: 12px;
}}
QFrame#divider {{
    background: rgba(0, 229, 255, 46);
    max-height: 1px;
    border: none;
}}

/* ---------------- 标题 ---------------- */
QLabel#homeTitle {{
    font-size: 34px;
    font-weight: 800;
    color: #EAFDFF;
}}
QLabel#homeSubtitle {{
    font-size: 15px;
    color: #7FA6BD;
}}
QLabel#pageTitle {{
    font-size: 26px;
    font-weight: 700;
    color: #EAFDFF;
    border-left: 3px solid #00E5FF;
    padding-left: 14px;
}}
QLabel#pageSubtitle {{
    font-size: 14px;
    color: #7FA6BD;
}}
QLabel#cardTitle {{
    font-size: 15px;
    font-weight: 600;
    color: #BFF4FF;
    border-left: 2px solid rgba(0, 229, 255, 150);
    padding-left: 8px;
}}
QLabel#fieldLabel {{
    font-size: 13px;
    color: #7FA6BD;
}}

/* ---------------- 输入控件 ---------------- */
QLineEdit, QComboBox, QDoubleSpinBox {{
    background: rgba(3, 10, 20, 220);
    border: 1px solid rgba(0, 229, 255, 56);
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 14px;
    color: #DDF6FF;
    selection-background-color: #00E5FF;
    selection-color: #021018;
}}
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid #00E5FF;
    background: rgba(0, 229, 255, 18);
}}
QLineEdit:disabled, QDoubleSpinBox:disabled, QComboBox:disabled {{
    background: rgba(255, 255, 255, 8);
    color: #46657A;
    border-color: rgba(255, 255, 255, 20);
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background: #08192A;
    border: 1px solid rgba(0, 229, 255, 80);
    border-radius: 6px;
    color: #DDF6FF;
    selection-background-color: rgba(0, 229, 255, 40);
    selection-color: #EAFDFF;
    outline: none;
}}
QDoubleSpinBox {{
    padding: 0px;
}}
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
    width: 0px;
    height: 0px;
    border: none;
}}
QDoubleSpinBox QLineEdit {{
    border: none;
    background: transparent;
    border-radius: 0px;
    padding: 0px 10px;
}}
QDoubleSpinBox QLineEdit:focus {{
    border: none;
}}

/* ---------------- 主按钮 ---------------- */
QPushButton#primary {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #00E5FF, stop:1 #4D7CFE);
    color: #021018;
    border: 1px solid rgba(160, 245, 255, 170);
    border-radius: 10px;
    padding: 12px 28px;
    font-size: 15px;
    font-weight: 700;
}}
QPushButton#primary:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #4DF0FF, stop:1 #7A9FFF);
}}
QPushButton#primary:pressed {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #00B9CC, stop:1 #3A63D6);
}}
QPushButton#primary:disabled {{
    background: rgba(0, 229, 255, 40);
    color: rgba(220, 250, 255, 90);
    border-color: rgba(0, 229, 255, 50);
}}

/* ---------------- 分段按钮 ---------------- */
QPushButton#segment {{
    background: rgba(8, 22, 38, 210);
    color: #9CC7DA;
    border: 1px solid rgba(0, 229, 255, 46);
    border-radius: 8px;
    padding: 9px 18px;
    font-size: 14px;
    font-weight: 500;
}}
QPushButton#segment:hover {{
    background: rgba(0, 229, 255, 24);
    border-color: rgba(0, 229, 255, 130);
    color: #E6FBFF;
}}
QPushButton#segment:checked {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 rgba(0, 229, 255, 60),
                                stop:1 rgba(77, 124, 254, 50));
    border: 1px solid #00E5FF;
    color: #EAFDFF;
    font-weight: 700;
}}

/* ---------------- 主题切换按钮 ---------------- */
QPushButton#themeToggle {{
    background: rgba(0, 229, 255, 14);
    color: #7FDCF2;
    border: 1px solid rgba(0, 229, 255, 64);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12px;
    text-align: left;
}}
QPushButton#themeToggle:hover {{
    background: rgba(0, 229, 255, 30);
    border-color: rgba(0, 229, 255, 150);
    color: #EAFDFF;
}}

/* ---------------- 结果展示 ---------------- */
QLabel#resultLabel {{
    font-size: 13px;
    color: #7FA6BD;
}}
QLabel#resultValue {{
    font-size: 20px;
    font-weight: 700;
    color: #EAFDFF;
}}
QLabel#resultValueAccent {{
    font-size: 22px;
    font-weight: 700;
    color: #00E5FF;
}}
QLabel#resultUnit {{
    font-size: 13px;
    color: #587B91;
}}
QLabel#note {{
    font-size: 13px;
    color: #7FA6BD;
}}
QLabel#checkDetail {{
    font-size: 13px;
    color: #CFEFFF;
}}
QLabel#conclusionOk {{
    font-size: 14px;
    font-weight: 700;
    color: #3BFF9A;
}}
QLabel#conclusionBad {{
    font-size: 14px;
    font-weight: 700;
    color: #FF4D6D;
}}
QLabel#conclusionWarn {{
    font-size: 14px;
    font-weight: 700;
    color: #FFB020;
}}

/* ---------------- 计算书 ---------------- */
QPlainTextEdit#report {{
    background: rgba(2, 8, 16, 220);
    border: 1px solid rgba(0, 229, 255, 50);
    border-radius: 8px;
    padding: 12px 14px;
    color: #B9E8FF;
    selection-background-color: rgba(0, 229, 255, 90);
    selection-color: #EAFDFF;
}}

/* ---------------- 占位页 ---------------- */
QLabel#placeholderTitle {{
    font-size: 22px;
    font-weight: 700;
    color: #EAFDFF;
}}
QLabel#placeholderText {{
    font-size: 14px;
    color: #7FA6BD;
}}

/* ---------------- 滚动区 ---------------- */
QScrollArea, QScrollArea > QWidget > QWidget {{
    background: transparent;
    border: none;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: rgba(0, 229, 255, 70);
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: rgba(0, 229, 255, 130);
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
}}
"""


# 模块加载时应用默认主题
apply_theme(DEFAULT_THEME)
