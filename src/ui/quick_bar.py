"""快速启动栏"""
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QVBoxLayout, QLabel,
                              QPushButton, QSizePolicy)
from PyQt6.QtCore import pyqtSignal, Qt
from src.core.scanner import AppInfo


class QuickLaunchBar(QFrame):
    """快速启动栏 — 显示收藏和最近使用的应用"""
    app_clicked = pyqtSignal(object)  # AppInfo

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('quick_bar')
        self.setFixedHeight(90)
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(18, 12, 18, 12)
        self._layout.setSpacing(8)

    def set_apps(self, apps: list[AppInfo]):
        """设置快速启动的应用列表"""
        # 清空
        while self._layout.count():
            child = self._layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # 取前 8 个（收藏优先 + 最近修改）
        favs = [a for a in apps if a.is_favorite]
        recent = [a for a in apps if not a.is_favorite and a.has_main]
        display = (favs + recent)[:8]

        for app in display:
            item = self._make_item(app)
            self._layout.addWidget(item)

        self._layout.addStretch()

    def _make_item(self, app: AppInfo) -> QPushButton:
        btn = QPushButton()
        btn.setObjectName('quick_item')
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedSize(78, 68)
        btn.setToolTip(app.name)
        btn.clicked.connect(lambda: self.app_clicked.emit(app))

        # 用 layout 排列
        layout = QVBoxLayout(btn)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        r, g, b = self._hex_to_rgb(app.color)
        icon = QLabel(app.icon)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet(f'''
            font-size: 22px;
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 rgba({r},{g},{b}, 0.2),
                stop:1 rgba({r},{g},{b}, 0.05));
            border-radius: 12px;
            padding: 6px;
        ''')
        icon.setFixedSize(42, 42)
        layout.addWidget(icon, alignment=Qt.AlignmentFlag.AlignCenter)

        # 用短名称，中文名优先
        short = app.name.split()[0] if ' ' in app.name else app.name
        if len(short) > 6:
            short = short[:6]
        name = QLabel(short)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setStyleSheet('font-size: 10px; color: #777;')
        layout.addWidget(name)

        return btn

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple:
        hex_color = hex_color.lstrip('#')
        return int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
