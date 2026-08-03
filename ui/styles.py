# UI Stylesheet and Colors for Tejas Masale Inventory System

PRIMARY_DARK = "#121824"       # Deep Space Dark Slate
SIDEBAR_BG = "#1a2333"         # Slate Dark Blue
CARD_BG = "#1e293b"           # Slate Grey Card
TEXT_COLOR = "#f8fafc"         # White
MUTED_TEXT = "#94a3b8"         # Muted Slate
ACCENT_ORANGE = "#f97316"      # Tejas Orange
ACCENT_HOVER = "#ea580c"       # Hover Orange
BORDER_COLOR = "#334155"       # Border Slate
INPUT_BG = "#0f172a"           # Slate Dark Input
SUCCESS_GREEN = "#10b981"      # Emerald green
DANGER_RED = "#ef4444"         # Rose red

QSS_STYLE = f"""
QMainWindow {{
    background-color: {PRIMARY_DARK};
}}

QWidget {{
    color: {TEXT_COLOR};
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}}

/* Sidebar styling */
#SidebarFrame {{
    background-color: {SIDEBAR_BG};
    border-right: 1px solid {BORDER_COLOR};
}}

/* Navigation buttons */
#NavButton {{
    background-color: transparent;
    color: {MUTED_TEXT};
    border: none;
    border-radius: 6px;
    padding: 12px 16px;
    text-align: left;
    font-weight: bold;
    font-size: 14px;
}}

#NavButton:hover {{
    background-color: rgba(249, 115, 22, 0.1);
    color: {ACCENT_ORANGE};
}}

#NavButton:checked {{
    background-color: {ACCENT_ORANGE};
    color: {TEXT_COLOR};
}}

/* Main Dashboard Cards */
#StatCard {{
    background-color: {CARD_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 12px;
    padding: 20px;
}}

#StatValue {{
    font-size: 26px;
    font-weight: bold;
    color: {ACCENT_ORANGE};
}}

#StatTitle {{
    font-size: 13px;
    color: {MUTED_TEXT};
    font-weight: bold;
    text-transform: uppercase;
}}

/* Input controls */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {{
    background-color: {INPUT_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 8px 12px;
    color: {TEXT_COLOR};
    selection-background-color: {ACCENT_ORANGE};
}}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid {ACCENT_ORANGE};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 10px;
}}

/* Action buttons */
QPushButton {{
    background-color: {CARD_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 8px 16px;
    color: {TEXT_COLOR};
    font-weight: bold;
}}

QPushButton:hover {{
    background-color: {BORDER_COLOR};
    border-color: {MUTED_TEXT};
}}

QPushButton#PrimaryButton {{
    background-color: {ACCENT_ORANGE};
    border: none;
    color: white;
}}

QPushButton#PrimaryButton:hover {{
    background-color: {ACCENT_HOVER};
}}

QPushButton#DangerButton {{
    background-color: {DANGER_RED};
    border: none;
    color: white;
}}

QPushButton#DangerButton:hover {{
    background-color: #b91c1c;
}}

/* Table styling */
QTableWidget {{
    background-color: {CARD_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    gridline-color: {BORDER_COLOR};
    selection-background-color: rgba(249, 115, 22, 0.2);
    selection-color: {TEXT_COLOR};
    outline: 0;
}}

QTableWidget::item {{
    padding: 10px;
    border-bottom: 1px solid {BORDER_COLOR};
}}

QTableWidget::item:focus {{
    background-color: rgba(249, 115, 22, 0.2);
    border: none;
    outline: none;
}}

QTableWidget QLineEdit {{
    background-color: {INPUT_BG};
    border: 1px solid {ACCENT_ORANGE};
    border-radius: 0px;
    padding: 0px 4px;
    margin: 0px;
}}

QHeaderView::section {{
    background-color: {SIDEBAR_BG};
    color: {MUTED_TEXT};
    padding: 8px;
    border: none;
    border-bottom: 2px solid {BORDER_COLOR};
    font-weight: bold;
    font-size: 13px;
}}

QScrollBar:vertical {{
    background-color: {PRIMARY_DARK};
    width: 10px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background-color: {BORDER_COLOR};
    min-height: 20px;
    border-radius: 5px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {MUTED_TEXT};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    border: none;
    background: none;
}}

/* Tab views */
QTabWidget::pane {{
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    background-color: {CARD_BG};
}}

QTabBar::tab {{
    background-color: {PRIMARY_DARK};
    border: 1px solid {BORDER_COLOR};
    border-bottom: none;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
    color: {MUTED_TEXT};
}}

QTabBar::tab:selected, QTabBar::tab:hover {{
    background-color: {CARD_BG};
    color: {TEXT_COLOR};
}}

/* Dialogs */
QDialog {{
    background-color: {PRIMARY_DARK};
    border: 1px solid {BORDER_COLOR};
}}
"""
