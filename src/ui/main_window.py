"""AppHub 主窗口"""
import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QLabel, QPushButton, QLineEdit, QScrollArea,
                              QFrame, QSizePolicy, QGridLayout, QButtonGroup)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from src.core.scanner import AppScanner, AppInfo
from src.ui.styles import STYLESHEET
from src.ui.app_card import AppCard
from src.ui.quick_bar import QuickLaunchBar

WORKSPACE = os.path.expanduser('~/Documents/workspace/python-workspace')


class MainWindow(QMainWindow):
    NAV_ITEMS = [
        ('🏠', '全部应用', 'all'),
        ('⭐', '收藏', 'fav'),
        ('🕐', '最近使用', 'recent'),
        ('🏃', '运行中', 'running'),
    ]

    CATEGORIES = ['全部', '💹 金融', '📚 学习', '🔧 工具', '🌐 Web']
    CAT_MAP = {'💹 金融': '金融', '📚 学习': '学习', '🔧 工具': '工具', '🌐 Web': 'Web'}

    def __init__(self):
        super().__init__()
        self.setWindowTitle('AppHub')
        self.setMinimumSize(1100, 750)
        self.resize(1100, 750)
        self.setStyleSheet(STYLESHEET)

        self.scanner = AppScanner(WORKSPACE)
        self.apps: list[AppInfo] = []
        self._current_nav = 'all'
        self._current_cat = '全部'
        self._search_text = ''

        self._init_ui()
        self._scan_and_refresh()

        # 定时刷新运行状态
        self._timer = QTimer()
        self._timer.timeout.connect(self._refresh_status)
        self._timer.start(5000)

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        body.addWidget(self._build_sidebar())
        body.addWidget(self._build_content(), stretch=1)

        root.addLayout(body, stretch=1)
        root.addWidget(self._build_status_bar())

    # === 侧边栏 ===
    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName('sidebar')
        sidebar.setFixedWidth(200)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 16)
        layout.setSpacing(0)

        # 品牌
        brand = QWidget()
        brand_layout = QVBoxLayout(brand)
        brand_layout.setContentsMargins(20, 0, 20, 16)

        icon_label = QLabel('🚀')
        icon_label.setFixedSize(36, 36)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet('''
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #6c5ce7, stop:1 #a29bfe);
            border-radius: 10px; font-size: 18px;
        ''')
        brand_layout.addWidget(icon_label)

        name = QLabel('AppHub')
        name.setObjectName('brand_name')
        brand_layout.addWidget(name)

        sub = QLabel('应用仪表盘')
        sub.setObjectName('brand_sub')
        brand_layout.addWidget(sub)
        layout.addWidget(brand)

        # 分隔线
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet('background: rgba(255,255,255,0.04);')
        layout.addWidget(sep)
        layout.addSpacing(8)

        # 导航
        sec = QLabel('   导航')
        sec.setStyleSheet('font-size: 10px; color: #444; letter-spacing: 1.5px; font-weight: 600; padding: 8px 14px 4px;')
        layout.addWidget(sec)

        self.nav_buttons = []
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        for i, (icon, text, key) in enumerate(self.NAV_ITEMS):
            btn = QPushButton(f'  {icon}  {text}')
            btn.setObjectName('nav_btn')
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, k=key: self._set_nav(k))
            if i == 0:
                btn.setChecked(True)
            self.nav_group.addButton(btn)
            layout.addWidget(btn)
            self.nav_buttons.append(btn)

        # 计数标签
        self.nav_count_labels = {}

        layout.addStretch()

        # 底部管理
        sep2 = QFrame()
        sep2.setFixedHeight(1)
        sep2.setStyleSheet('background: rgba(255,255,255,0.04);')
        layout.addWidget(sep2)

        sec2 = QLabel('   管理')
        sec2.setStyleSheet('font-size: 10px; color: #444; letter-spacing: 1.5px; font-weight: 600; padding: 8px 14px 4px;')
        layout.addWidget(sec2)

        btn_dir = QPushButton('  📁  项目目录')
        btn_dir.setObjectName('nav_btn')
        btn_dir.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_dir.clicked.connect(lambda: os.system(f'open "{WORKSPACE}"'))
        layout.addWidget(btn_dir)

        btn_refresh = QPushButton('  🔄  刷新扫描')
        btn_refresh.setObjectName('nav_btn')
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.clicked.connect(self._scan_and_refresh)
        layout.addWidget(btn_refresh)

        # 版本
        ver = QLabel('v1.0.0')
        ver.setStyleSheet('color: #333; font-size: 10px; padding: 12px 20px;')
        layout.addWidget(ver)

        return sidebar

    # === 内容区 ===
    def _build_content(self) -> QWidget:
        content = QWidget()
        content.setObjectName('content_area')
        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 24, 24, 16)
        layout.setSpacing(16)

        # 标题行
        header = QHBoxLayout()
        title = QLabel('我的 <span style="color:#a29bfe">应用</span>')
        title.setObjectName('page_title')
        title.setTextFormat(Qt.TextFormat.RichText)
        header.addWidget(title)
        header.addStretch()

        self.search_box = QLineEdit()
        self.search_box.setObjectName('search_box')
        self.search_box.setPlaceholderText('🔍  搜索应用...')
        self.search_box.setFixedWidth(260)
        self.search_box.textChanged.connect(self._on_search)
        header.addWidget(self.search_box)
        layout.addLayout(header)

        # 快速启动栏
        self.quick_bar = QuickLaunchBar()
        self.quick_bar.app_clicked.connect(self._launch_app)
        layout.addWidget(self.quick_bar)

        # 分类标签
        tags_row = QHBoxLayout()
        tags_row.setSpacing(8)
        self.tag_buttons = []
        self.tag_group = QButtonGroup(self)
        self.tag_group.setExclusive(True)

        for i, cat in enumerate(self.CATEGORIES):
            btn = QPushButton(cat)
            btn.setObjectName('tag_btn')
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, c=cat: self._set_category(c))
            if i == 0:
                btn.setChecked(True)
            self.tag_group.addButton(btn)
            tags_row.addWidget(btn)
            self.tag_buttons.append(btn)
        tags_row.addStretch()
        layout.addLayout(tags_row)

        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(14)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(self.grid_widget)
        layout.addWidget(scroll, stretch=1)

        return content

    # === 状态栏 ===
    def _build_status_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName('status_bar')
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 20, 0)

        self.status_dot = QLabel('●')
        self.status_dot.setStyleSheet('color: #2ecc71; font-size: 8px;')
        layout.addWidget(self.status_dot)

        self.status_text = QLabel(f'项目目录: {WORKSPACE}')
        self.status_text.setObjectName('status_text')
        layout.addWidget(self.status_text)
        layout.addStretch()

        self.status_count = QLabel('')
        self.status_count.setObjectName('status_text')
        layout.addWidget(self.status_count)

        return bar

    # === 逻辑 ===
    def _scan_and_refresh(self):
        self.apps = self.scanner.scan()
        self._refresh_ui()

    def _refresh_status(self):
        self.scanner.refresh_running_status()
        running = sum(1 for a in self.apps if a.is_running)
        self.status_count.setText(f'{len(self.apps)} 个应用 │ {running} 个运行中')

    def _refresh_ui(self):
        self._refresh_status()
        self.quick_bar.set_apps(self.apps)
        self._refresh_grid()

    def _refresh_grid(self):
        """根据筛选条件刷新网格"""
        # 清空
        while self.grid_layout.count():
            child = self.grid_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        filtered = self._get_filtered_apps()

        if not filtered:
            empty = QLabel('没有找到匹配的应用')
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet('color: #555; font-size: 14px; padding: 60px;')
            self.grid_layout.addWidget(empty, 0, 0, 1, 3)
            return

        cols = 3
        for i, app in enumerate(filtered):
            card = AppCard(app)
            card.launch_requested.connect(self._launch_app)
            card.stop_requested.connect(self._stop_app)
            card.folder_requested.connect(self._open_folder)
            card.terminal_requested.connect(self._open_terminal)
            card.favorite_toggled.connect(self._toggle_favorite)
            self.grid_layout.addWidget(card, i // cols, i % cols)

        # 填充空位使卡片不被拉伸
        remainder = len(filtered) % cols
        if remainder:
            for c in range(remainder, cols):
                spacer = QWidget()
                self.grid_layout.addWidget(spacer, len(filtered) // cols, c)

    def _get_filtered_apps(self) -> list[AppInfo]:
        apps = self.apps

        # 导航筛选
        if self._current_nav == 'fav':
            apps = [a for a in apps if a.is_favorite]
        elif self._current_nav == 'running':
            apps = [a for a in apps if a.is_running]
        elif self._current_nav == 'recent':
            apps = sorted(apps, key=lambda a: a.last_modified, reverse=True)[:6]

        # 分类筛选
        if self._current_cat != '全部':
            cat = self.CAT_MAP.get(self._current_cat, self._current_cat)
            apps = [a for a in apps if a.category == cat]

        # 搜索
        if self._search_text:
            q = self._search_text.lower()
            apps = [a for a in apps if q in a.name.lower() or q in a.dir_name.lower()
                    or q in a.description.lower()]

        return apps

    def _set_nav(self, key: str):
        self._current_nav = key
        self._refresh_grid()

    def _set_category(self, cat: str):
        self._current_cat = cat
        self._refresh_grid()

    def _on_search(self, text: str):
        self._search_text = text.strip()
        self._refresh_grid()

    def _launch_app(self, app: AppInfo):
        self.scanner.launch_app(app)
        self.status_text.setText(f'已启动: {app.name}')
        QTimer.singleShot(1000, self._refresh_ui)

    def _stop_app(self, app: AppInfo):
        self.scanner.stop_app(app)
        self.status_text.setText(f'已停止: {app.name}')
        QTimer.singleShot(500, self._refresh_ui)

    def _open_folder(self, app: AppInfo):
        self.scanner.open_in_finder(app)

    def _open_terminal(self, app: AppInfo):
        self.scanner.open_in_terminal(app)

    def _toggle_favorite(self, app: AppInfo):
        self.scanner.toggle_favorite(app)
        self._refresh_ui()
