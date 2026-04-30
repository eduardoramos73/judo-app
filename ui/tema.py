import os
import sys

_modo_atual = "dark"


def _cfg_path() -> str:
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "tema.cfg")


# ── Paleta Ramos ─────────────────────────────────────────────
# Slate (Tailwind):
#   50:#f8fafc  100:#f1f5f9  200:#e2e8f0  300:#cbd5e1
#   400:#94a3b8  500:#64748b  600:#475569  700:#334155
#   800:#1e293b  900:#0f172a  950:#020617
# Blue: 500:#3b82f6  600:#2563eb  700:#1d4ed8

DARK = """
QMainWindow, QDialog {
    background-color: #0f172a;
}
QWidget {
    background-color: #0f172a;
    color: #e2e8f0;
}
QLabel {
    background-color: transparent;
    color: #e2e8f0;
}

/* -- Sidebar ------------------------------------------------ */
QWidget#sidebar_header {
    background-color: #020617;
}
QLabel#sidebar_title {
    color: #ffffff;
    background: transparent;
}
QLabel#sidebar_subtitle {
    color: #64748b;
    background: transparent;
}
QFrame#sidebar_sep {
    background-color: #1e293b;
    max-height: 1px;
    border: none;
}
QFrame#content_divider {
    background-color: #1e293b;
    max-width: 1px;
    border: none;
}
QListWidget#sidebar {
    background: #020617;
    color: #cbd5e1;
    border: none;
    padding-top: 8px;
}
QListWidget#sidebar::item { padding: 11px 16px; border-radius: 6px; margin: 1px 6px; }
QListWidget#sidebar::item:selected {
    background: #2563eb;
    color: #ffffff;
    border-left: none;
}
QListWidget#sidebar::item:hover:!selected { background: #1e293b; }
QWidget#sidebar_bottom {
    background: #020617;
    border: none;
}
QPushButton#btn_tema {
    background-color: #020617;
    color: #64748b;
    border: none;
    border-top: 1px solid #1e293b;
    border-radius: 0;
    padding: 10px;
    font-size: 12px;
    text-align: left;
    padding-left: 18px;
}
QPushButton#btn_tema:hover { background-color: #0f172a; }

/* -- Botoes ------------------------------------------------- */
QPushButton {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 6px 16px;
}
QPushButton:hover { background-color: #334155; }
QPushButton:pressed { background-color: #475569; }

/* -- Inputs ------------------------------------------------- */
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 6px 8px;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #3b82f6;
}
QComboBox {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 5px 10px;
}
QComboBox:focus { border: 1px solid #3b82f6; }
QComboBox QAbstractItemView {
    background-color: #1e293b;
    color: #e2e8f0;
    selection-background-color: #334155;
    border: 1px solid #334155;
}
QSpinBox, QDateEdit, QTimeEdit {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 5px;
}
QSpinBox:focus, QDateEdit:focus, QTimeEdit:focus {
    border: 1px solid #3b82f6;
}

/* -- Tabela ------------------------------------------------- */
QTableWidget {
    background-color: #1e293b;
    color: #e2e8f0;
    gridline-color: #334155;
    alternate-background-color: #162032;
    border: none;
    border-radius: 12px;
}
QTableWidget QHeaderView::section {
    background-color: #0f172a;
    color: #94a3b8;
    border: none;
    border-bottom: 1px solid #334155;
    padding: 8px 10px;
    font-weight: 600;
}
QTableWidget::item { padding: 6px 8px; }
QTableWidget::item:hover { background-color: #253346; }
QTableWidget::item:selected {
    background-color: #2563eb;
    color: #ffffff;
}

/* -- Tabs --------------------------------------------------- */
QTabWidget::pane {
    border: 1px solid #334155;
    border-radius: 8px;
    top: -1px;
}
QTabBar::tab {
    background: #1e293b;
    color: #94a3b8;
    padding: 8px 20px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    border: 1px solid #334155;
    border-bottom: none;
}
QTabBar::tab:selected {
    background: #0f172a;
    color: #ffffff;
    border-bottom: 2px solid #2563eb;
}
QTabBar::tab:hover:!selected {
    background: #334155;
    color: #e2e8f0;
}

/* -- GroupBox ------------------------------------------------ */
QGroupBox {
    border: 1px solid #334155;
    border-radius: 12px;
    margin-top: 14px;
    padding-top: 8px;
    font-weight: bold;
    color: #e2e8f0;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 10px;
    left: 12px;
    color: #3b82f6;
}

/* -- Checkbox ----------------------------------------------- */
QCheckBox { color: #e2e8f0; background: transparent; }
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #334155;
    background: #1e293b;
}
QCheckBox::indicator:checked {
    background: #2563eb;
    border-color: #2563eb;
}

/* -- Scrollbar ---------------------------------------------- */
QScrollBar:vertical { background-color: #0f172a; width: 6px; border: none; }
QScrollBar::handle:vertical { background-color: #334155; border-radius: 3px; min-height: 20px; }
QScrollBar:horizontal { background-color: #0f172a; height: 6px; border: none; }
QScrollBar::handle:horizontal { background-color: #334155; border-radius: 3px; min-width: 20px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }

/* -- Labels auxiliares -------------------------------------- */
QLabel#lbl_dica {
    color: #64748b;
    font-size: 10px;
    background: transparent;
}

/* -- Colunas semana ----------------------------------------- */
QListWidget {
    background-color: #0f172a;
    border: none;
}
QListWidget::item { padding: 4px 6px; color: #e2e8f0; }
QListWidget::item:hover { background-color: #1e293b; }
QListWidget::item:selected {
    background-color: #2563eb;
    color: #ffffff;
}

/* -- Calendario --------------------------------------------- */
QCalendarWidget QWidget#qt_calendar_navigationbar {
    background-color: #1e293b;
    border-bottom: 1px solid #334155;
    padding: 2px;
}
QCalendarWidget QToolButton {
    color: #e2e8f0;
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
}
QCalendarWidget QToolButton:hover { background-color: #334155; }
QCalendarWidget QMenu {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
}
QCalendarWidget QSpinBox {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 6px;
    selection-background-color: #334155;
    selection-color: #e2e8f0;
}
QCalendarWidget QAbstractItemView {
    background-color: #0f172a;
    color: #e2e8f0;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
    gridline-color: #1e293b;
    outline: none;
}
QCalendarWidget QAbstractItemView:disabled { color: #334155; }

/* -- Tooltip ------------------------------------------------ */
QToolTip {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    padding: 6px 10px;
    border-radius: 8px;
}
"""

LIGHT = """
QMainWindow, QDialog {
    background-color: #f1f5f9;
}
QWidget {
    background-color: #f1f5f9;
    color: #1e293b;
}
QLabel {
    background-color: transparent;
    color: #1e293b;
}

/* -- Sidebar ------------------------------------------------ */
QWidget#sidebar_header {
    background-color: #0f172a;
}
QLabel#sidebar_title {
    color: #ffffff;
    background: transparent;
}
QLabel#sidebar_subtitle {
    color: #64748b;
    background: transparent;
}
QFrame#sidebar_sep {
    background-color: #1e293b;
    max-height: 1px;
    border: none;
}
QFrame#content_divider {
    background-color: #e2e8f0;
    max-width: 1px;
    border: none;
}
QListWidget#sidebar {
    background: #0f172a;
    color: #cbd5e1;
    border: none;
    padding-top: 8px;
}
QListWidget#sidebar::item { padding: 11px 16px; border-radius: 6px; margin: 1px 6px; }
QListWidget#sidebar::item:selected {
    background: #2563eb;
    color: #ffffff;
    border-left: none;
}
QListWidget#sidebar::item:hover:!selected { background: #1e293b; }
QWidget#sidebar_bottom {
    background: #0f172a;
    border: none;
}
QPushButton#btn_tema {
    background-color: #0f172a;
    color: #64748b;
    border: none;
    border-top: 1px solid #1e293b;
    border-radius: 0;
    padding: 10px;
    font-size: 12px;
    text-align: left;
    padding-left: 18px;
}
QPushButton#btn_tema:hover { background-color: #1e293b; }

/* -- Botoes ------------------------------------------------- */
QPushButton {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 6px 16px;
}
QPushButton:hover { background-color: #f8fafc; border-color: #cbd5e1; }
QPushButton:pressed { background-color: #e2e8f0; }

/* -- Inputs ------------------------------------------------- */
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 6px 8px;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #3b82f6;
}
QComboBox {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 5px 10px;
}
QComboBox:focus { border: 1px solid #3b82f6; }
QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #1e293b;
    selection-background-color: #eff6ff;
    border: 1px solid #e2e8f0;
}
QSpinBox, QDateEdit, QTimeEdit {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 5px;
}
QSpinBox:focus, QDateEdit:focus, QTimeEdit:focus {
    border: 1px solid #3b82f6;
}

/* -- Tabela ------------------------------------------------- */
QTableWidget {
    background-color: #ffffff;
    color: #1e293b;
    gridline-color: #f1f5f9;
    alternate-background-color: #f8fafc;
    border: none;
    border-radius: 12px;
}
QTableWidget QHeaderView::section {
    background-color: #f8fafc;
    color: #475569;
    border: none;
    border-bottom: 1px solid #e2e8f0;
    padding: 8px 10px;
    font-weight: 600;
}
QTableWidget::item { padding: 6px 8px; }
QTableWidget::item:hover { background-color: #f8fafc; }
QTableWidget::item:selected {
    background-color: #eff6ff;
    color: #1e293b;
}

/* -- Tabs --------------------------------------------------- */
QTabWidget::pane {
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    top: -1px;
}
QTabBar::tab {
    background: #ffffff;
    color: #64748b;
    padding: 8px 20px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    border: 1px solid #e2e8f0;
    border-bottom: none;
}
QTabBar::tab:selected {
    background: #f1f5f9;
    color: #1e293b;
    border-bottom: 2px solid #2563eb;
}
QTabBar::tab:hover:!selected {
    background: #f8fafc;
    color: #1e293b;
}

/* -- GroupBox ------------------------------------------------ */
QGroupBox {
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    margin-top: 14px;
    padding-top: 8px;
    font-weight: bold;
    color: #1e293b;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 10px;
    left: 12px;
    color: #2563eb;
}

/* -- Checkbox ----------------------------------------------- */
QCheckBox { color: #1e293b; background: transparent; }
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #cbd5e1;
    background: #ffffff;
}
QCheckBox::indicator:checked {
    background: #2563eb;
    border-color: #2563eb;
}

/* -- Scrollbar ---------------------------------------------- */
QScrollBar:vertical { background-color: #f1f5f9; width: 6px; border: none; }
QScrollBar::handle:vertical { background-color: #cbd5e1; border-radius: 3px; min-height: 20px; }
QScrollBar:horizontal { background-color: #f1f5f9; height: 6px; border: none; }
QScrollBar::handle:horizontal { background-color: #cbd5e1; border-radius: 3px; min-width: 20px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }

/* -- Labels auxiliares -------------------------------------- */
QLabel#lbl_dica {
    color: #94a3b8;
    font-size: 10px;
    background: transparent;
}

/* -- Colunas semana ----------------------------------------- */
QListWidget {
    background-color: #ffffff;
    border: none;
}
QListWidget::item { padding: 4px 6px; color: #1e293b; }
QListWidget::item:hover { background-color: #f8fafc; }
QListWidget::item:selected {
    background-color: #eff6ff;
    color: #1e293b;
}

/* -- Calendario --------------------------------------------- */
QCalendarWidget QWidget#qt_calendar_navigationbar {
    background-color: #f8fafc;
    border-bottom: 1px solid #e2e8f0;
    padding: 2px;
}
QCalendarWidget QToolButton {
    color: #1e293b;
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 11px;
}
QCalendarWidget QToolButton:hover { background-color: #e2e8f0; }
QCalendarWidget QMenu {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #e2e8f0;
}
QCalendarWidget QSpinBox {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    selection-background-color: #eff6ff;
}
QCalendarWidget QAbstractItemView {
    background-color: #ffffff;
    color: #1e293b;
    selection-background-color: #2563eb;
    selection-color: #ffffff;
    gridline-color: #f1f5f9;
    outline: none;
}
QCalendarWidget QAbstractItemView:disabled { color: #cbd5e1; }

/* -- Tooltip ------------------------------------------------ */
QToolTip {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #e2e8f0;
    padding: 6px 10px;
    border-radius: 8px;
}
"""


def aplicar(app, modo: str):
    global _modo_atual
    _modo_atual = modo
    app.setStyleSheet(DARK if modo == "dark" else LIGHT)


def alternar(app) -> str:
    novo = "light" if _modo_atual == "dark" else "dark"
    aplicar(app, novo)
    salvar(novo)
    return novo


def salvar(modo: str):
    try:
        with open(_cfg_path(), "w") as f:
            f.write(modo)
    except Exception:
        pass


def carregar() -> str:
    try:
        with open(_cfg_path()) as f:
            return f.read().strip()
    except Exception:
        return "dark"


def modo_atual() -> str:
    return _modo_atual
