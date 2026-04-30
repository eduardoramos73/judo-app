from datetime import date
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QMenu,
    QFileDialog,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtPrintSupport import QPrinter
import database
from ui.frequencia import FrequenciaDialog

STATUS_COR = {
    "presente": "#a6e3a1",
    "falta": "#f38ba8",
    "cancelada": "#fab387",
}

DIAS_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


class AulasDiaWidget(QWidget):
    def __init__(self):
        super().__init__()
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
        btn_imprimir = QPushButton("Imprimir Lista")
        btn_imprimir.setFixedWidth(120)
        btn_imprimir.clicked.connect(self._imprimir_lista)
        cab.addWidget(btn_imprimir)
        layout.addLayout(cab)

        lbl_dica = QLabel("Clique duplo ou clique direito para marcar frequência.")
        lbl_dica.setObjectName("lbl_dica")
        layout.addWidget(lbl_dica)

        # Tabela
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(4)
        self.tabela.setHorizontalHeaderLabels(["Horário", "Aluno", "Status", "Observação"])
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.doubleClicked.connect(self._abrir_dialogo)
        self.tabela.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tabela.customContextMenuRequested.connect(self._menu_contexto)
        layout.addWidget(self.tabela)

        self._carregar()

    def _carregar(self):
        hoje = date.today()
        dia_semana = DIAS_SEMANA[hoje.weekday()]
        data_fmt = hoje.strftime("%d/%m/%Y")

        self._data_str = hoje.isoformat()
        aulas = database.get_aulas_por_data(self._data_str)
        aulas_ord = sorted(aulas, key=lambda a: a["hora_inicio"])

        self.titulo.setText(f"Aulas de Hoje — {dia_semana}, {data_fmt}  ({len(aulas_ord)} aulas)")

        self.tabela.setRowCount(0)
        self._aulas = aulas_ord

        for aula in aulas_ord:
            r = self.tabela.rowCount()
            self.tabela.insertRow(r)

            hora_fim_txt = f"–{aula['hora_fim']}" if aula["hora_fim"] else ""
            horario = f"{aula['hora_inicio']}{hora_fim_txt}"
            exp_txt = " [exp]" if aula["experimental"] else ""

            freq = database.get_frequencia(aula["id"], self._data_str)
            status = freq["status"] if freq else "—"
            observacao = (freq["observacao"] or "") if freq else ""

            self.tabela.setItem(r, 0, self._item(horario))
            self.tabela.setItem(r, 1, self._item(aula["aluno_nome"] + exp_txt))

            status_item = self._item(status.capitalize() if status != "—" else "—")
            cor = STATUS_COR.get(status)
            if cor:
                status_item.setBackground(QColor(cor))
            elif aula["experimental"]:
                for col in range(self.tabela.columnCount()):
                    if self.tabela.item(r, col):
                        self.tabela.item(r, col).setBackground(QColor("#cba6f7"))
            self.tabela.setItem(r, 2, status_item)
            self.tabela.setItem(r, 3, self._item(observacao))

    def _menu_contexto(self, pos):
        row = self.tabela.rowAt(pos.y())
        if row < 0 or row >= len(self._aulas):
            return
        aula = self._aulas[row]

        menu = QMenu(self)
        menu.addAction("Presente").triggered.connect(
            lambda: self._setar_status(aula["id"], "presente"))
        menu.addAction("Falta").triggered.connect(
            lambda: self._setar_status(aula["id"], "falta"))
        menu.addAction("Cancelada").triggered.connect(
            lambda: self._setar_status(aula["id"], "cancelada"))
        menu.addSeparator()
        menu.addAction("Abrir detalhes...").triggered.connect(
            lambda: self._abrir_dialogo_row(row))
        menu.exec_(self.tabela.mapToGlobal(pos))

    def _setar_status(self, aula_id, status):
        database.upsert_frequencia(aula_id, self._data_str, status)
        self._carregar()

    def _abrir_dialogo(self, index):
        self._abrir_dialogo_row(index.row())

    def _abrir_dialogo_row(self, row):
        if row >= len(self._aulas):
            return
        aula = self._aulas[row]
        dlg = FrequenciaDialog(
            self,
            aula_id=aula["id"],
            data_str=self._data_str,
            aluno_nome=aula["aluno_nome"],
        )
        if dlg.exec_():
            self._carregar()

    def _imprimir_lista(self):
        hoje = date.today()
        data_fmt = hoje.strftime("%d/%m/%Y")
        dia_semana = DIAS_SEMANA[hoje.weekday()]

        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar Lista de Presença",
            f"lista_presenca_{hoje.isoformat()}.pdf", "PDF (*.pdf)"
        )
        if not caminho:
            return

        from PyQt5.QtGui import QTextDocument
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(caminho)

        linhas = ""
        for aula in self._aulas:
            hora_fim_txt = f"–{aula['hora_fim']}" if aula["hora_fim"] else ""
            horario = f"{aula['hora_inicio']}{hora_fim_txt}"
            exp_txt = " [exp]" if aula["experimental"] else ""
            linhas += (
                f"<tr>"
                f"<td>{horario}</td>"
                f"<td>{aula['aluno_nome']}{exp_txt}</td>"
                f"<td style='width:140px'>&nbsp;</td>"
                f"</tr>"
            )

        html = f"""
        <h2>Lista de Presença — {dia_semana}, {data_fmt}</h2>
        <p>{len(self._aulas)} alunos</p>
        <table border="1" cellspacing="0" cellpadding="6" width="100%">
            <tr><th>Horário</th><th>Aluno</th><th>Assinatura</th></tr>
            {linhas}
        </table>
        """

        doc = QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

    def _item(self, texto):
        item = QTableWidgetItem(str(texto))
        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
        return item
