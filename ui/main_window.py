from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QListWidget, QListWidgetItem, QStackedWidget, QPushButton,
    QApplication, QLabel, QFrame,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

MENU_ITENS = [
    ("🏠", "Dashboard"),
    ("👥", "Alunos"),
    ("📋", "Aulas do Dia"),
    ("📅", "Aulas da Semana"),
    ("🗓", "Calendário"),
    ("💰", "Pagamentos"),
    ("📈", "Gráficos"),
    ("📄", "Relatórios"),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("suave.app")
        self.setMinimumSize(1080, 660)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Sidebar ────────────────────────────────────────────
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Cabeçalho com nome do app
        header = QWidget()
        header.setObjectName("sidebar_header")
        header.setFixedHeight(72)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(16, 14, 16, 10)
        header_layout.setSpacing(2)
        lbl_nome = QLabel("suave.app")
        lbl_nome.setFont(QFont("Segoe UI", 13, QFont.Bold))
        lbl_nome.setObjectName("sidebar_title")
        header_layout.addWidget(lbl_nome)
        lbl_sub = QLabel("Gerenciamento de Alunos")
        lbl_sub.setFont(QFont("Segoe UI", 8))
        lbl_sub.setObjectName("sidebar_subtitle")
        header_layout.addWidget(lbl_sub)
        sidebar_layout.addWidget(header)

        # Separador
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setObjectName("sidebar_sep")
        sidebar_layout.addWidget(sep)

        # Menu de navegação
        self.menu = QListWidget()
        self.menu.setObjectName("sidebar")
        self.menu.setFont(QFont("Segoe UI", 10))
        sidebar_layout.addWidget(self.menu)

        for icone, nome in MENU_ITENS:
            item = QListWidgetItem(f"  {icone}  {nome}")
            item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.menu.addItem(item)

        # Botão de tema no rodapé
        bottom = QWidget()
        bottom.setObjectName("sidebar_bottom")
        bottom.setFixedHeight(44)
        bottom_layout = QVBoxLayout(bottom)
        bottom_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_tema = QPushButton()
        self.btn_tema.setObjectName("btn_tema")
        self.btn_tema.setFixedHeight(44)
        self.btn_tema.setToolTip("Alternar tema claro/escuro")
        self.btn_tema.clicked.connect(self._alternar_tema)
        bottom_layout.addWidget(self.btn_tema)
        sidebar_layout.addWidget(bottom)

        # ── Divisor visual ─────────────────────────────────────
        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setObjectName("content_divider")

        # ── Área de conteúdo ───────────────────────────────────
        self.stack = QStackedWidget()
        self._carregar_telas()

        self.menu.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.menu.setCurrentRow(0)

        layout.addWidget(sidebar)
        layout.addWidget(divider)
        layout.addWidget(self.stack)

        self._sync_btn_tema()

    def _carregar_telas(self):
        from ui.dashboard import DashboardWidget
        from ui.alunos_lista import AlunosListaWidget
        from ui.aulas_dia import AulasDiaWidget
        from ui.aulas_semana import AulasSemanaWidget
        from ui.calendario import CalendarioWidget
        from ui.pagamentos import PagamentosWidget
        from ui.graficos import GraficosWidget
        from ui.relatorio import RelatorioWidget

        self.stack.addWidget(DashboardWidget())
        self.stack.addWidget(AlunosListaWidget())
        self.stack.addWidget(AulasDiaWidget())
        self.stack.addWidget(AulasSemanaWidget())
        self.stack.addWidget(CalendarioWidget())
        self.stack.addWidget(PagamentosWidget())
        self.stack.addWidget(GraficosWidget())
        self.stack.addWidget(RelatorioWidget())

    def _alternar_tema(self):
        from ui import tema
        tema.alternar(QApplication.instance())
        self._sync_btn_tema()

    def _sync_btn_tema(self):
        from ui import tema
        if tema.modo_atual() == "dark":
            self.btn_tema.setText("☀  Tema Claro")
        else:
            self.btn_tema.setText("☾  Tema Escuro")
