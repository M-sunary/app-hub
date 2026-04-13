"""应用卡片组件"""
from PyQt6.QtWidgets import (QFrame, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QSizePolicy)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QColor, QPainter, QLinearGradient, QBrush

from src.core.scanner import AppInfo


class AppCard(QFrame):
    """单个应用卡片"""
    launch_requested = pyqtSignal(object)
    stop_requested = pyqtSignal(object)
    folder_requested = pyqtSignal(object)
    terminal_requested = pyqtSignal(object)
    favorite_toggled = pyqtSignal(object)

    def __init__(self, app: AppInfo, parent=None):
        super().__init__(parent)
        self.app = app
        self.setObjectName('app_card')
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(165)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._init_ui()

    def _elide(self, text: str, max_chars: int) -> str:
        """截断文本"""
        if len(text) <= max_chars:
            return text
        return text[:max_chars - 1] + '…'

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 12)
        layout.setSpacing(6)

        # === 顶部：图标 + 名称 + 收藏 ===
        top = QHBoxLayout()
        top.setSpacing(10)

        icon_label = QLabel(self.app.icon)
        icon_label.setFixedSize(40, 40)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        r, g, b = self._hex_to_rgb(self.app.color)
        icon_label.setStyleSheet(f'''
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 rgba({r},{g},{b},0.2), stop:1 rgba({r},{g},{b},0.05));
            border-radius: 11px; font-size: 19px;
        ''')
        top.addWidget(icon_label)

        info = QVBoxLayout()
        info.setSpacing(2)

        name = QLabel(self._elide(self.app.name, 18))
        name.setObjectName('app_name')
        name.setToolTip(self.app.name)
        info.addWidget(name)

        tech_text = ' · '.join(self.app.tech_stack[:3])
        tech = QLabel(self._elide(tech_text, 25))
        tech.setObjectName('app_tech')
        tech.setToolTip(' · '.join(self.app.tech_stack))
        info.addWidget(tech)

        top.addLayout(info, stretch=1)

        self.fav_btn = QPushButton('⭐' if self.app.is_favorite else '☆')
        self.fav_btn.setObjectName('fav_btn')
        self.fav_btn.setFixedSize(24, 24)
        self.fav_btn.clicked.connect(lambda: self.favorite_toggled.emit(self.app))
        top.addWidget(self.fav_btn)

        layout.addLayout(top)

        # === 描述 ===
        desc = QLabel(self._elide(self.app.description or '暂无描述', 36))
        desc.setObjectName('app_desc')
        desc.setWordWrap(True)
        desc.setFixedHeight(30)
        desc.setToolTip(self.app.description)
        layout.addWidget(desc)

        layout.addStretch()

        # === 底部：状态 + 操作 ===
        bottom = QHBoxLayout()
        bottom.setSpacing(6)

        dot_color = '#2ecc71' if (self.app.is_running or self.app.has_main) else '#555'
        status_dot = QLabel('●')
        status_dot.setStyleSheet(f'color: {dot_color}; font-size: 8px;')
        bottom.addWidget(status_dot)

        status = QLabel(f'{self.app.status_text} · {self.app.modified_text}')
        status.setObjectName('app_status')
        bottom.addWidget(status)
        bottom.addStretch()

        # 操作按钮
        if self.app.is_running:
            btn = QPushButton('⏹')
            btn.setObjectName('stop_btn')
            btn.setToolTip('停止')
            btn.clicked.connect(lambda: self.stop_requested.emit(self.app))
            bottom.addWidget(btn)
        elif self.app.has_main:
            btn = QPushButton('▶')
            btn.setObjectName('run_btn')
            btn.setToolTip('运行')
            btn.clicked.connect(lambda: self.launch_requested.emit(self.app))
            bottom.addWidget(btn)

        folder_btn = QPushButton('📁')
        folder_btn.setObjectName('folder_btn')
        folder_btn.setToolTip('打开目录')
        folder_btn.clicked.connect(lambda: self.folder_requested.emit(self.app))
        bottom.addWidget(folder_btn)

        term_btn = QPushButton('⌨')
        term_btn.setObjectName('term_btn')
        term_btn.setToolTip('终端打开')
        term_btn.clicked.connect(lambda: self.terminal_requested.emit(self.app))
        bottom.addWidget(term_btn)

        layout.addLayout(bottom)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor(self.app.color)
        gradient = QLinearGradient(0, 0, self.width(), 0)
        gradient.setColorAt(0, color)
        color.setAlpha(0)
        gradient.setColorAt(1, color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawRect(0, 0, self.width(), 2)
        painter.end()

    def update_app(self, app: AppInfo):
        self.app = app
        self.fav_btn.setText('⭐' if app.is_favorite else '☆')

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple:
        hex_color = hex_color.lstrip('#')
        return int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
