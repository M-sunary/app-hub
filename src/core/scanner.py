"""应用扫描和管理核心逻辑"""
import os
import json
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class AppInfo:
    """应用信息"""
    name: str                    # 显示名称
    dir_name: str               # 目录名
    path: str                   # 绝对路径
    description: str = ''       # 描述
    tech_stack: list = field(default_factory=list)  # 技术栈标签
    category: str = '工具'      # 分类
    icon: str = '📦'            # emoji 图标
    color: str = '#6c5ce7'      # 主题色
    has_main: bool = False      # 有 main.py
    has_start_sh: bool = False  # 有 start.sh
    has_requirements: bool = False
    launch_cmd: Optional[list] = None  # 自定义启动命令
    last_modified: float = 0    # 时间戳
    is_running: bool = False    # 是否运行中
    is_favorite: bool = False   # 是否收藏
    pid: Optional[int] = None   # 运行中的进程 PID

    @property
    def modified_text(self) -> str:
        """友好的修改时间"""
        now = time.time()
        diff = now - self.last_modified
        if diff < 60:
            return '刚刚'
        elif diff < 3600:
            return f'{int(diff/60)}分钟前'
        elif diff < 86400:
            return f'{int(diff/3600)}小时前'
        elif diff < 86400 * 2:
            return '昨天'
        elif diff < 86400 * 30:
            return f'{int(diff/86400)}天前'
        else:
            return time.strftime('%m月%d日', time.localtime(self.last_modified))

    @property
    def status_text(self) -> str:
        if self.is_running:
            return '运行中'
        elif self.has_main or self.launch_cmd:
            return '可运行'
        else:
            return '开发中'


# 预定义的应用元数据（可以后续做成配置文件）
APP_META = {
    'stock-radar': {'name': 'StockRadar 股票雷达', 'icon': '📡', 'color': '#e74c3c', 'category': '金融',
                    'desc': '智能尾盘选股工具，支持自定义筛选条件、分时图和飞书推送'},
    'wealth-lens': {'name': 'WealthLens 财富透视', 'icon': '💰', 'color': '#3498db', 'category': '金融',
                    'desc': '个人财富管理与资产分析工具，可视化资产配置和收益趋势'},
    'stock-prediction-app': {'name': '股票预测', 'icon': '📈', 'color': '#2ecc71', 'category': '金融',
                             'desc': '基于机器学习的股票走势预测工具，支持多模型和回测'},
    'portal-user-manage-tauri': {'name': 'Portal管理 Tauri版', 'icon': '🖥️', 'color': '#00b894', 'category': '工具',
                                 'desc': 'Tauri版Portal用户管理，桌面端跨平台应用'},
    'portal-user-manage': {'name': 'Portal 用户管理', 'icon': '👤', 'color': '#f1c40f', 'category': '工具',
                           'desc': 'Portal平台用户管理工具，批量操作和用户标记'},
    'vocab-card': {'name': 'Vocab Card 单词卡片', 'icon': '🔤', 'color': '#e67e22', 'category': '学习',
                   'desc': '英语单词卡片学习应用，AI辅助多种会话学习模式'},
    'kids-learning-app': {'name': 'Kids Learning 儿童学习', 'icon': '👶', 'color': '#9b59b6', 'category': '学习',
                          'desc': '儿童互动学习应用，寓教于乐帮助孩子学习基础知识'},
    'log-analysizer-app': {'name': '日志分析器', 'icon': '📋', 'color': '#1abc9c', 'category': '工具',
                           'desc': '日志文件分析工具，多格式解析和可视化统计'},
    'menubar-app': {'name': 'MenuBar App', 'icon': '🔧', 'color': '#e91e63', 'category': '工具',
                    'desc': 'macOS菜单栏工具应用，快捷操作和系统监控'},
    'StatusBarApp': {'name': 'StatusBar 状态栏', 'icon': '📊', 'color': '#fd79a8', 'category': '工具',
                     'desc': 'macOS状态栏监控应用'},
    'toolbox-app': {'name': 'Toolbox 工具箱', 'icon': '🧰', 'color': '#636e72', 'category': '工具',
                    'desc': '常用工具集合，提升开发效率'},
    'app-hub': {'name': 'AppHub 仪表盘', 'icon': '🚀', 'color': '#6c5ce7', 'category': '工具',
                'desc': '应用仪表盘，聚合展示并快捷启动本地Python项目'},
    'stock-alert': {'name': 'Stock Alert 交易提醒', 'icon': '🔔', 'color': '#e17055', 'category': '金融',
                   'desc': 'A股交易提醒工具，定时分析分时量能并通过飞书推送'},
}

# 常见技术栈关键词检测
TECH_KEYWORDS = {
    'PyQt6': 'PyQt6', 'PyQt5': 'PyQt5', 'tkinter': 'Tkinter',
    'flask': 'Flask', 'django': 'Django', 'fastapi': 'FastAPI',
    'akshare': 'AKShare', 'pandas': 'Pandas', 'numpy': 'NumPy',
    'scikit-learn': 'ML', 'sklearn': 'ML', 'torch': 'PyTorch',
    'tensorflow': 'TensorFlow', 'matplotlib': 'Matplotlib',
    'requests': 'Requests', 'aiohttp': 'AioHTTP',
}


class AppScanner:
    """扫描和管理应用"""

    def __init__(self, workspace: str):
        self.workspace = Path(workspace).expanduser()
        self.config_path = self.workspace / '.apphub.json'
        self.apps: list[AppInfo] = []
        self._config = self._load_config()

    def _load_config(self) -> dict:
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text())
            except Exception:
                pass
        return {'favorites': [], 'categories': {}, 'icons': {}, 'hidden': []}

    def _save_config(self):
        self.config_path.write_text(json.dumps(self._config, ensure_ascii=False, indent=2))

    def scan(self) -> list[AppInfo]:
        """扫描工作目录下的所有项目"""
        self.apps = []
        if not self.workspace.exists():
            return self.apps

        for entry in sorted(self.workspace.iterdir()):
            if not entry.is_dir() or entry.name.startswith('.'):
                continue

            # 跳过非项目目录
            if entry.name in ('python-envs', '__pycache__'):
                continue
            if entry.name in self._config.get('hidden', []):
                continue

            app = self._scan_project(entry)
            if app:
                self.apps.append(app)

        # 按最后修改时间排序
        self.apps.sort(key=lambda a: a.last_modified, reverse=True)
        return self.apps

    def _scan_project(self, path: Path) -> Optional[AppInfo]:
        """扫描单个项目目录"""
        try:
            dir_name = path.name
            meta = APP_META.get(dir_name, {})

            has_main = (path / 'main.py').exists()
            has_start_sh = (path / 'start.sh').exists()
            has_req = (path / 'requirements.txt').exists()

            # 无 main.py/start.sh 也无 requirements.txt，可能不是项目
            if not has_main and not has_start_sh and not has_req and not (path / 'README.md').exists():
                return None

            # 获取描述
            desc = meta.get('desc', '')
            if not desc:
                readme = path / 'README.md'
                if readme.exists():
                    try:
                        lines = readme.read_text(errors='ignore').splitlines()
                        for line in lines:
                            line = line.strip()
                            if line and not line.startswith('#'):
                                desc = line[:100]
                                break
                    except Exception:
                        pass

            # 检测技术栈（最多3个，Python不算）
            tech = ['Python']
            if has_req:
                try:
                    req_text = (path / 'requirements.txt').read_text(errors='ignore').lower()
                    for kw, label in TECH_KEYWORDS.items():
                        if kw.lower() in req_text and label not in tech:
                            tech.append(label)
                            if len(tech) >= 3:  # Python + 2个
                                break
                except Exception:
                    pass

            # 获取最后修改时间
            try:
                mtime = path.stat().st_mtime
            except Exception:
                mtime = 0

            # 分类
            category = self._config.get('categories', {}).get(dir_name, meta.get('category', '工具'))

            app = AppInfo(
                name=meta.get('name', dir_name),
                dir_name=dir_name,
                path=str(path),
                description=desc,
                tech_stack=tech,
                category=category,
                icon=self._config.get('icons', {}).get(dir_name, meta.get('icon', '📦')),
                color=meta.get('color', '#6c5ce7'),
                has_main=has_main,
                has_start_sh=has_start_sh,
                has_requirements=has_req,
                last_modified=mtime,
                is_favorite=dir_name in self._config.get('favorites', []),
            )

            # 检测是否运行中
            self._check_running(app)
            return app
        except Exception as e:
            # 扫描单个项目失败时记录错误但不中断整体扫描
            print(f'扫描项目 {path.name} 失败: {e}')
            return None

    def _check_running(self, app: AppInfo):
        """检测应用是否在运行"""
        try:
            result = subprocess.run(
                ['pgrep', '-f', f'python.*{app.dir_name}/main.py'],
                capture_output=True, text=True, timeout=2
            )
            if result.stdout.strip():
                pids = result.stdout.strip().splitlines()
                app.is_running = True
                app.pid = int(pids[0])
        except Exception:
            pass

    def launch_app(self, app: AppInfo) -> Optional[subprocess.Popen]:
        """启动应用"""
        if not app.has_main and not app.has_start_sh:
            return None

        try:
            # 优先使用 start.sh
            if app.has_start_sh:
                proc = subprocess.Popen(
                    ['bash', 'start.sh'],
                    cwd=app.path,
                    start_new_session=True,
                )
            else:
                main_py = os.path.join(app.path, 'main.py')
                proc = subprocess.Popen(
                    ['python3', main_py],
                    cwd=app.path,
                    start_new_session=True,
                )
            app.is_running = True
            app.pid = proc.pid
            return proc
        except Exception as e:
            print(f'启动失败: {e}')
            return None

    def stop_app(self, app: AppInfo):
        """停止应用"""
        if app.pid:
            try:
                os.kill(app.pid, 15)  # SIGTERM
                app.is_running = False
                app.pid = None
            except ProcessLookupError:
                app.is_running = False
                app.pid = None

    def open_in_finder(self, app: AppInfo):
        subprocess.Popen(['open', app.path])

    def open_in_terminal(self, app: AppInfo):
        script = f'tell application "Terminal" to do script "cd {app.path}"'
        subprocess.Popen(['osascript', '-e', script])

    def toggle_favorite(self, app: AppInfo):
        app.is_favorite = not app.is_favorite
        favs = self._config.get('favorites', [])
        if app.is_favorite and app.dir_name not in favs:
            favs.append(app.dir_name)
        elif not app.is_favorite and app.dir_name in favs:
            favs.remove(app.dir_name)
        self._config['favorites'] = favs
        self._save_config()

    def refresh_running_status(self):
        for app in self.apps:
            old = app.is_running
            app.is_running = False
            app.pid = None
            self._check_running(app)
