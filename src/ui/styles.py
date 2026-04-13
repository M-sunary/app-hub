"""AppHub 全局样式表"""

STYLESHEET = '''
/* === 全局 === */
QWidget {
    font-family: -apple-system, 'PingFang SC', 'SF Pro Display', 'Helvetica Neue', sans-serif;
    color: #e0e0e0;
}

QMainWindow {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #0a0a1a, stop:0.5 #121228, stop:1 #0d1b2a);
}

/* === 侧边栏 === */
#sidebar {
    background: rgba(12, 12, 28, 0.98);
    border-right: 1px solid rgba(255,255,255,0.04);
}

#brand_name {
    font-size: 16px; font-weight: bold; color: #e0e0e0;
}
#brand_sub {
    font-size: 10px; color: #555;
}

#nav_btn {
    text-align: left;
    padding: 10px 16px;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    color: #666;
    background: transparent;
    margin: 2px 8px;
}
#nav_btn:hover {
    background: rgba(255,255,255,0.03);
    color: #aaa;
}
#nav_btn[checked="true"], #nav_btn:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(108,92,231,0.12), stop:1 rgba(108,92,231,0.02));
    color: #a29bfe;
}

/* === 搜索框 === */
#search_box {
    background: rgba(32, 32, 64, 0.5);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px;
    padding: 8px 16px;
    font-size: 13px;
    color: #e0e0e0;
}
#search_box:focus {
    border-color: rgba(108,92,231,0.3);
}

/* === 分类标签 === */
#tag_btn {
    padding: 5px 14px;
    border-radius: 18px;
    font-size: 11px;
    font-weight: 500;
    border: 1px solid rgba(255,255,255,0.04);
    background: rgba(255,255,255,0.02);
    color: #666;
}
#tag_btn:hover {
    color: #aaa;
    border-color: rgba(255,255,255,0.08);
}
#tag_btn:checked, #tag_btn[checked="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 rgba(108,92,231,0.2), stop:1 rgba(162,155,254,0.1));
    color: #a29bfe;
    border-color: rgba(108,92,231,0.3);
}

/* === 应用卡片 === */
#app_card {
    background: rgba(20, 20, 45, 0.85);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 0;
}
#app_card:hover {
    background: rgba(28, 28, 55, 0.95);
    border-color: rgba(108,92,231,0.25);
}

#app_name {
    font-size: 13px; font-weight: 600; color: #e0e0e0;
}
#app_tech {
    font-size: 10px; color: #555;
}
#app_desc {
    font-size: 11px; color: #777; line-height: 1.4;
}
#app_status {
    font-size: 10px; color: #666;
}

/* === 操作按钮 === */
#run_btn {
    background: rgba(46, 204, 113, 0.15);
    color: #2ecc71;
    border: none; border-radius: 6px;
    padding: 4px 8px; font-size: 12px;
    min-width: 26px; min-height: 26px;
}
#run_btn:hover { background: rgba(46, 204, 113, 0.25); }

#stop_btn {
    background: rgba(231, 76, 60, 0.15);
    color: #e74c3c;
    border: none; border-radius: 6px;
    padding: 4px 8px; font-size: 12px;
    min-width: 26px; min-height: 26px;
}
#stop_btn:hover { background: rgba(231, 76, 60, 0.25); }

#folder_btn {
    background: rgba(108, 92, 231, 0.15);
    color: #a29bfe;
    border: none; border-radius: 6px;
    padding: 4px 8px; font-size: 12px;
    min-width: 26px; min-height: 26px;
}
#folder_btn:hover { background: rgba(108, 92, 231, 0.25); }

#term_btn {
    background: rgba(255,255,255,0.05);
    color: #888;
    border: none; border-radius: 6px;
    padding: 4px 8px; font-size: 12px;
    min-width: 26px; min-height: 26px;
}
#term_btn:hover { background: rgba(255,255,255,0.1); }

#fav_btn {
    background: transparent;
    border: none;
    font-size: 14px;
    padding: 2px;
}

/* === 快速启动栏 === */
#quick_bar {
    background: rgba(32, 32, 64, 0.3);
    border: 1px solid rgba(255,255,255,0.03);
    border-radius: 14px;
}

#quick_item {
    background: transparent;
    border: none;
    border-radius: 10px;
    padding: 8px 12px;
}
#quick_item:hover {
    background: rgba(255,255,255,0.03);
}

/* === 内容区 === */
#content_area {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0e0e24, stop:1 #121230);
    border: none;
}

/* === 状态栏 === */
#status_bar {
    background: rgba(12, 12, 28, 0.98);
    border-top: 1px solid rgba(255,255,255,0.04);
    padding: 0 20px;
    min-height: 28px; max-height: 28px;
}
#status_text {
    font-size: 11px; color: #444;
}

/* === 页面标题 === */
#page_title {
    font-size: 20px; font-weight: bold; color: #e0e0e0;
}

/* === 滚动条 === */
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical {
    width: 5px; background: transparent;
}
QScrollBar::handle:vertical {
    background: #2a2a4a; border-radius: 3px; min-height: 30px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0; background: none;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}
'''
