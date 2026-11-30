@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在打包 exe（首次打包需要 1~2 分钟）...
python -m PyInstaller --noconfirm --clean --onefile --noconsole --name "结构设计原理计算工具" main.py
echo.
echo 打包完成，可执行文件位于 dist\ 目录下。
pause
