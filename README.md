# 结构设计原理 · 构件计算工具

配合《结构设计原理》课程的桌面计算工具，用于钢筋混凝土及钢结构构件的承载力计算与验算。界面采用苹果（Apple）设计风格，可打包为独立 exe 分享使用。

## 功能

### 已实现
- **受弯构件 · 正截面受弯承载力**（单筋矩形截面）
  - 配筋计算：已知弯矩设计值 M，求所需受拉钢筋面积 As
  - 承载力验算：已知钢筋面积 As，求正截面受弯承载力 Mu
  - 自动验算：超筋（ξ ≤ ξb）、最小配筋率（ρ ≥ ρmin）

### 规划中
- 受压构件（轴心受压 / 偏心受压）
- 受拉 / 受扭构件
- 钢结构构件（轴心受力 / 受弯 / 压弯）

## 计算依据

- 依据 GB 50010-2010《混凝土结构设计规范》
- 材料强度取设计值：混凝土 fc / ft，钢筋 fy（HPB300、HRB335、HRB400、HRB500）

## 本地运行

```bash
pip install -r requirements.txt
python main.py
```

## 打包为 exe

```bash
build.bat          # 或执行以下命令
python -m PyInstaller --noconfirm --clean --onefile --noconsole --name "结构设计原理计算工具" main.py
```

打包产物位于 `dist/` 目录，可直接分享给他人（无需安装 Python）。

## 项目结构

```
结构设计原理/
├── main.py                  # 程序入口
├── requirements.txt
├── build.bat                # 打包脚本
├── app/
│   ├── data.py              # 材料强度与规范参数表
│   ├── calc/                # 计算逻辑（纯函数，与界面解耦）
│   │   └── flexure.py       #   受弯构件正截面计算
│   └── ui/                  # 界面（PySide6）
│       ├── theme.py         #   苹果风格主题 / QSS
│       ├── base.py          #   卡片、阴影、表单等组件
│       ├── main_window.py   #   主窗口（侧边栏导航）
│       └── flexure_page.py  #   受弯构件页面
└── tests/
    └── test_flexure.py      # 单元测试
```

## 开发

```bash
python -m unittest tests.test_flexure   # 运行测试
```
