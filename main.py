"""《结构设计原理》构件计算工具 —— 程序入口。"""

import sys

from PySide6.QtWidgets import QApplication

from app import APP_NAME
from app.ui import theme
from app.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")  # 保证 QSS 在各平台渲染一致
    theme.apply_theme(theme.DEFAULT_THEME)
    app.setStyleSheet(theme.qss())

    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
