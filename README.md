# AppHub - 工作空间仪表盘

一个 PyQt6 桌面应用，用于管理和启动 `~/Documents/workspace/python-workspace` 中的所有 Python 项目。

## 功能

- 自动扫描工作空间中的所有项目
- 支持启动、停止应用
- 收藏夹和最近使用记录
- 按类别筛选和搜索
- 实时显示应用运行状态

## 运行

```bash
pip install -r requirements.txt
python main.py
```

## 技术栈

- PyQt6 >= 6.6.0

## 项目结构

```
main.py              # 入口点
src/
  core/
    scanner.py      # 项目扫描和启动逻辑
  ui/
    main_window.py # 主窗口
    app_card.py    # 项目卡片组件
    quick_bar.py   # 快捷启动栏
    styles.py     # 样式定义
```