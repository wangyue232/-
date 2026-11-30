"""主题与全局样式 —— 苹果（Apple）设计风格。

配色参考 Apple 官网 / macOS 系统风格：
浅灰背景、白色圆角卡片、柔和阴影、苹果蓝主色、克制的留白与排版。
"""


class Palette:
    """全局调色板。"""

    BG = "#F5F5F7"            # 窗口背景（苹果灰）
    SIDEBAR = "#FBFBFD"       # 侧边栏背景（近白）
    CARD = "#FFFFFF"          # 卡片背景
    TEXT = "#1D1D1F"          # 主文字
    TEXT_SEC = "#6E6E73"      # 次要文字
    TEXT_TERT = "#86868B"     # 更次要文字
    BORDER = "#E5E5EA"        # 边框 / 分隔线
    ACCENT = "#0071E3"        # 苹果蓝
    ACCENT_HOVER = "#0077ED"
    ACCENT_PRESSED = "#0060C9"
    SELECT_BG = "#E8F1FD"     # 选中项浅蓝背景
    GREEN = "#34C759"         # 成功
    ORANGE = "#FF9500"        # 警告
    RED = "#FF3B30"           # 错误


# 苹果系统字体栈（Windows 上回退到 Segoe UI / 微软雅黑）
FONT = '"Segoe UI", "Microsoft YaHei UI", "PingFang SC", "SF Pro Text", sans-serif'


def qss() -> str:
    """返回应用级 QSS 样式表。"""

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

/* ---------------- 卡片 ---------------- */
QFrame#card {{
    background: {p.CARD};
    border-radius: 14px;
}}

/* ---------------- 标题 ---------------- */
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
QDoubleSpinBox {{
    padding-right: 6px;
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
QScrollArea {{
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
