from datetime import date, timedelta
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QFrame, QScrollArea, QMenu,
    QFileDialog,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import database
from ui.frequencia import FrequenciaDialog
from ui import tema

STATUS_COR_CLARO = {
    "presente":  ("#1e8a4c", "#ffffff"),
    "falta":     ("#c0392b", "#ffffff"),
    "cancelada": ("#d4680a", "#ffffff"),
}
STATUS_COR_ESCURO = {
    "presente":  ("#1e8a4c", "#ffffff"),
    "falta":     ("#c0392b", "#ffffff"),
    "cancelada": ("#d4680a", "#ffffff"),
}

DIAS_SEMANA = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


class AulasSemanaWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._entradas = {}  # dia_index -> [(aula, data_str)]

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Cabeçalho
        cab = QHBoxLayout()
        self.titulo = QLabel()
        self.titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))
        cab.addWidget(self.titulo)
        cab.addStretch()
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.setFixedWidth(100)
        btn_atualizar.clicked.connect(self._carregar)
        cab.addWidget(btn_atualizar)
        btn_imprimir = QPushButton("Imprimir Semana")
        btn_imprimir.setFixedWidth(130)
        btn_imprimir.clicked.connect(self._imprimir_semana)
        cab.addWidget(btn_imprimir)
        layout.addLayout(cab)

        lbl_dica = QLabel("Clique duplo ou clique direito para marcar frequência.")
        lbl_dica.setObjectName("lbl_dica")
        layout.addWidget(lbl_dica)

        # Scroll horizontal com 7 colunas
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        container = QWidget()
        self.grid = QHBoxLayout(container)
        self.grid.setSpacing(6)
        self.grid.setContentsMargins(0, 0, 0, 0)

        self._listas = []
        hoje = date.today()
        segunda = hoje - timedelta(days=hoje.weekday())

        for i in range(7):
            dia = segunda + timedelta(days=i)
            col = QFrame()
            col.setFrameShape(QFrame.StyledPanel)
            col_layout = QVBoxLayout(col)
            col_layout.setContentsMargins(6, 6, 6, 6)
            col_layout.setSpacing(4)

            # Header do dia
            nome_dia = DIAS_SEMANA[i]
            data_fmt = dia.strftime("%d/%m")
            header = QLabel(f"{nome_dia}\n{data_fmt}")
            header.setAlignment(Qt.AlignCenter)
            header.setFont(QFont("Segoe UI", 10, QFont.Bold))
            escuro = tema.modo_atual() == "dark"
            if dia == hoje:
                bg = "#313244" if escuro else "#d0ddf8"
                fg = "#89b4fa" if escuro else "#1a3a88"
            else:
                bg = "#24243e" if escuro else "#e8e8f4"
                fg = "#cdd6f4" if escuro else "#333355"
            header.setStyleSheet(
                f"background: {bg}; color: {fg}; border-radius: 4px; padding: 4px;"
            )
            col_layout.addWidget(header)

            # Lista de aulas do dia
            lista = QListWidget()
            lista.setMinimumWidth(130)
            lista_bg = "#1e1e2e" if escuro else "#ffffff"
            lista.setStyleSheet(f"QListWidget {{ border: none; background: {lista_bg}; }}")
            lista.doubleClicked.connect(lambda idx, i=i: self._abrir_dialogo(i, idx.row()))
            lista.setContextMenuPolicy(Qt.CustomContextMenu)
            lista.customContextMenuRequested.connect(lambda pos, i=i: self._menu_contexto(i, pos))
            col_layout.addWidget(lista)

            self._listas.append(lista)
            self.grid.addWidget(col)

        scroll.setWidget(container)
        layout.addWidget(scroll)

        self._carregar()

    def _carregar(self):
        hoje = date.today()
        segunda = hoje - timedelta(days=hoje.weekday())
        domingo = segunda + timedelta(days=6)

        self._entradas = {i: [] for i in range(7)}
        total_semana = 0

        for i in range(7):
            dia = segunda + timedelta(days=i)
            data_str = dia.isoformat()
            aulas = sorted(database.get_aulas_por_data(data_str), key=lambda a: a["hora_inicio"])
            total_semana += len(aulas)

            lista = self._listas[i]
            lista.clear()

            for aula in aulas:
                self._entradas[i].append((aula, data_str))

                freq = database.get_frequencia(aula["id"], data_str)
                status = freq["status"] if freq else None

                hora_fim_txt = f"–{aula['hora_fim']}" if aula["hora_fim"] else ""
                horario = f"{aula['hora_inicio']}{hora_fim_txt}"
                exp_txt = " [exp]" if aula["experimental"] else ""
                texto = f"{horario}\n{aula['aluno_nome']}{exp_txt}"

                item = QListWidgetItem(texto)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                item.setFont(QFont("Segoe UI", 10, QFont.Bold))

                escuro = tema.modo_atual() == "dark"
                if status:
                    bg, fg = STATUS_COR_ESCURO[status] if escuro else STATUS_COR_CLARO[status]
                    item.setBackground(QColor(bg))
                    item.setForeground(QColor(fg))
                elif aula["experimental"]:
                    item.setBackground(QColor("#6d28d9"))
                    item.setForeground(QColor("#ffffff"))
                else:
                    if escuro:
                        item.setBackground(QColor("#313244"))
                        item.setForeground(QColor("#cdd6f4"))
                    else:
                        item.setBackground(QColor("#e8e8f8"))
                        item.setForeground(QColor("#1a1a2e"))

                lista.addItem(item)

        self.titulo.setText(
            f"Aulas da Semana — {segunda.strftime('%d/%m')} a {domingo.strftime('%d/%m/%Y')}  ({total_semana} aulas)"
        )

    def _menu_contexto(self, dia_idx, pos):
        lista = self._listas[dia_idx]
        item = lista.itemAt(pos)
        if item is None:
            return
        row = lista.row(item)
        entradas = self._entradas.get(dia_idx, [])
        if row >= len(entradas):
            return
        aula, data_str = entradas[row]

        menu = QMenu(self)
        menu.addAction("Presente").triggered.connect(
            lambda: self._setar_status(aula["id"], data_str, "presente"))
        menu.addAction("Falta").triggered.connect(
            lambda: self._setar_status(aula["id"], data_str, "falta"))
        menu.addAction("Cancelada").triggered.connect(
            lambda: self._setar_status(aula["id"], data_str, "cancelada"))
        menu.addSeparator()
        menu.addAction("Abrir detalhes...").triggered.connect(
            lambda: self._abrir_dialogo(dia_idx, row))
        menu.exec_(lista.mapToGlobal(pos))

    def _setar_status(self, aula_id, data_str, status):
        database.upsert_frequencia(aula_id, data_str, status)
        self._carregar()

    def _imprimir_semana(self):
        hoje = date.today()
        segunda = hoje - timedelta(days=hoje.weekday())
        domingo = segunda + timedelta(days=6)

        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar PDF",
            f"aulas_semana_{segunda.isoformat()}.pdf", "PDF (*.pdf)"
        )
        if not caminho:
            return

        from PyQt5.QtGui import QTextDocument
        from PyQt5.QtPrintSupport import QPrinter
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(caminho)

        DIAS_NOMES = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
        secoes = ""
        for i in range(7):
            dia = segunda + timedelta(days=i)
            entradas = self._entradas.get(i, [])
            if not entradas:
                continue
            linhas = ""
            for aula, _ in entradas:
                hora_fim_txt = f"–{aula['hora_fim']}" if aula["hora_fim"] else ""
                exp_txt = " [exp]" if aula["experimental"] else ""
                linhas += (
                    f"<tr>"
                    f"<td>{aula['hora_inicio']}{hora_fim_txt}</td>"
                    f"<td>{aula['aluno_nome']}{exp_txt}</td>"
                    f"<td style='width:140px'>&nbsp;</td>"
                    f"</tr>"
                )
            secoes += (
                f"<h3>{DIAS_NOMES[i]} — {dia.strftime('%d/%m/%Y')}</h3>"
                f"<table border='1' cellspacing='0' cellpadding='5' width='100%'>"
                f"<tr><th>Horário</th><th>Aluno</th><th>Assinatura</th></tr>"
                f"{linhas}</table>"
            )

        html = (
            f"<h2>Aulas da Semana — {segunda.strftime('%d/%m')} a {domingo.strftime('%d/%m/%Y')}</h2>"
            f"{secoes}"
        )
        doc = QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

    def _abrir_dialogo(self, dia_idx, row_idx):
        entradas = self._entradas.get(dia_idx, [])
        if row_idx >= len(entradas):
            return
        aula, data_str = entradas[row_idx]
        dlg = FrequenciaDialog(
            self,
            aula_id=aula["id"],
            data_str=data_str,
            aluno_nome=aula["aluno_nome"],
        )
        if dlg.exec_():
            self._carregar()
