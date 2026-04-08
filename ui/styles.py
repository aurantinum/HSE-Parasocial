"""Centralized CSS/QSS styling for the application."""

GLOBAL_BG = "background-color: #121212; color: #CCCCCC;"
DIALOG_BG = "background-color: #222222; color: #E0E0E0;"

HEADER_TEXT = "font-size: 18px; font-weight: bold; color: #CCCCCC;"
SUBHEADER_TEXT = "font-size: 16px; font-weight: bold; color: #4CAF50;"

INPUT_STYLE = "background-color: #222222; color: #CCCCCC; border: 1px solid #444444; padding: 5px;"
CHECKBOX_STYLE = "color: #CCCCCC; font-size: 14px; padding: 5px;"
COMBO_STYLE = "background-color: #333; color: white; padding: 5px; border: 1px solid #555;"

BTN_BASE = "background-color: #2b2b2b; color: #CCCCCC; border: 1px solid #444; padding: 6px;"
BTN_PRIMARY = "background-color: #2196F3; color: white; border: 1px solid #444; padding: 4px;"
BTN_SUCCESS = "background-color: #4A5D4E; color: #E0E0E0; border: 1px solid #5A6D5E; padding: 6px;"
BTN_DANGER = "background-color: #6B4C4C; color: #E0E0E0; border: 1px solid #7B5C5C; padding: 6px;"
BTN_DARK = "background-color: #2a2a2a; color: #AAAAAA; border: 1px solid #444; padding: 4px;"
BTN_CREATE = "background-color: #333333; color: #FFFFFF; font-weight: bold; border: 1px solid #555; padding: 8px;"

TABLE_STYLE = """
    QTableWidget { background-color: #1e1e1e; color: #CCCCCC; border: 1px solid #333333; gridline-color: #444; font-size: 13px;}
    QHeaderView::section { background-color: #2a2a2a; color: white; border: 1px solid #444; padding: 4px; font-weight: bold; }
    QTableWidget::item:selected { background-color: #3a3a3a; color: white; }
"""

TAB_STYLE = """
    QTabWidget::pane { border: 1px solid #333; } 
    QTabBar::tab { background: #2a2a2a; color: #AAAAAA; padding: 8px; border: 1px solid #333;} 
    QTabBar::tab:selected { background: #3a3a3a; color: #FFFFFF; }
"""

TERMINAL_STYLE = """
    background-color: #1e1e1e; 
    color: #E0E0E0; 
    border: 1px solid #333333; 
    font-family: Consolas, monospace; 
    font-size: 13px;
"""