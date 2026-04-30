from datetime import date
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QDialog, QFormLayout, QComboBox, QDoubleSpinBox, QDateEdit,
    QTextEdit, QDialogButtonBox, QSpinBox, QMenu, QApplication,
    QFileDialog, QMessageBox,
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtPrintSupport import QPrinter
import database

MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
         "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]

STATUS_COR = {
    "pago":     "#a6e3a1",
    "pendente": "#f9e2af",
    "atrasado": "#f38ba8",
    "isento":   "#89dceb",
}

STATUS_OPCOES = ["pendente", "pago", "atrasado", "isento"]


class PagamentosWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        titulo = QLabel("Pagamentos")
        titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(titulo)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Mês:"))
        self.combo_mes = QComboBox()
        self.combo_mes.setMinimumWidth(120)
        for m in MESES:
            self.combo_mes.addItem(m)
        self.combo_mes.setCurrentIndex(date.today().month - 1)
        ctrl.addWidget(self.combo_mes)
        ctrl.addSpacing(12)
        ctrl.addWidget(QLabel("Ano:"))
        self.spin_ano = QSpinBox()
        self.spin_ano.setRange(2020, 2040)
        self.spin_ano.setValue(date.today().year)
        ctrl.addWidget(self.spin_ano)
        ctrl.addSpacing(16)
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.setFixedWidth(90)
        btn_atualizar.clicked.connect(self._carregar)
        ctrl.addWidget(btn_atualizar)
        ctrl.addSpacing(16)
        btn_pdf = QPushButton("Exportar PDF")
        btn_pdf.setFixedWidth(110)
        btn_pdf.clicked.connect(self._exportar_pdf)
        ctrl.addWidget(btn_pdf)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        self.lbl_resumo = QLabel()
        self.lbl_resumo.setFont(QFont("Segoe UI", 10))
        layout.addWidget(self.lbl_resumo)

        lbl_dica = QLabel("Clique direito para marcar rapidamente  |  Duplo clique para editar detalhes")
        lbl_dica.setObjectName("lbl_dica")
        layout.addWidget(lbl_dica)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(5)
        self.tabela.setHorizontalHeaderLabels(
            ["Aluno", "Status", "Valor (R$)", "Data Pagamento", "Observação"])
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.doubleClicked.connect(self._editar_pagamento)
        self.tabela.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tabela.customContextMenuRequested.connect(self._menu_contexto)
        layout.addWidget(self.tabela)

        self._rows = []
        self._carregar()
        self.combo_mes.currentIndexChanged.connect(self._carregar)
        self.spin_ano.valueChanged.connect(self._carregar)

    def _carregar(self):
        mes = self.combo_mes.currentIndex() + 1
        ano = self.spin_ano.value()
        self._rows = list(database.get_pagamentos_mes(mes, ano))

        resumo = database.get_resumo_pagamentos(mes, ano)
        pagos = resumo["pagos"] or 0
        isentos = resumo["isentos"] or 0
        total_alunos = resumo["total_alunos"] or 0
        pendentes = total_alunos - pagos - isentos
        total_valor = resumo["total_valor"] or 0.0
        self.lbl_resumo.setText(
            f"<b>{total_alunos}</b> alunos  |  "
            f"Pagos: <b>{pagos}</b>  |  "
            f"Pendentes: <b>{pendentes}</b>  |  "
            f"Isentos: <b>{isentos}</b>  |  "
            f"Total: <b>R$ {total_valor:,.2f}</b>"
        )

        self.tabela.setRowCount(0)
        for row in self._rows:
            r = self.tabela.rowCount()
            self.tabela.insertRow(r)
            status = row["status"] or "pendente"
            valor_txt = f"{row['valor']:.2f}" if row["valor"] else "—"
            data_pag = row["data_pagamento"] or ""
            if data_pag:
                parts = data_pag.split("-")
                data_pag = f"{parts[2]}/{parts[1]}/{parts[0]}"
            self.tabela.setItem(r, 0, self._item(row["nome"]))
            status_item = self._item(status.capitalize())
            cor = STATUS_COR.get(status)
            if cor:
                status_item.setBackground(QColor(cor))
                status_item.setForeground(QColor("#1e1e2e"))
            self.tabela.setItem(r, 1, status_item)
            self.tabela.setItem(r, 2, self._item(valor_txt))
            self.tabela.setItem(r, 3, self._item(data_pag))
            self.tabela.setItem(r, 4, self._item(row["observacao"] or ""))

    def _menu_contexto(self, pos):
        row = self.tabela.rowAt(pos.y())
        if row < 0 or row >= len(self._rows):
            return
        dados = self._rows[row]
        mes = self.combo_mes.currentIndex() + 1
        ano = self.spin_ano.value()
        menu = QMenu(self)
        for s in STATUS_OPCOES:
            menu.addAction(f"Marcar {s.capitalize()}").triggered.connect(
                lambda checked, st=s: self._marcar_status(dados["aluno_id"], mes, ano, st))
        menu.addSeparator()
        menu.addAction("Editar detalhes...").triggered.connect(
            lambda: self._editar_pagamento_row(row))
        menu.addAction("Copiar lembrete WhatsApp").triggered.connect(
            lambda: self._copiar_lembrete_whatsapp(dados["aluno_id"], mes, ano))
        menu.exec_(self.tabela.mapToGlobal(pos))

    def _marcar_status(self, aluno_id, mes, ano, status):
        database.upsert_pagamento(aluno_id, mes, ano, {
            "valor": None,
            "status": status,
            "data_pagamento": date.today().isoformat() if status == "pago" else None,
            "observacao": None,
        })
        self._carregar()

    def _editar_pagamento(self, index):
        self._editar_pagamento_row(index.row())

    def _editar_pagamento_row(self, row):
        if row < 0 or row >= len(self._rows):
            return
        dados = self._rows[row]
        mes = self.combo_mes.currentIndex() + 1
        ano = self.spin_ano.value()
        dlg = PagamentoDialog(self, dados=dados, mes=mes, ano=ano)
        if dlg.exec_():
            database.upsert_pagamento(dados["aluno_id"], mes, ano, dlg.resultado())
            self._carregar()

    def _copiar_lembrete_whatsapp(self, aluno_id, mes, ano):
        aluno = database.get_aluno(aluno_id)
        if not aluno:
            return
        responsavel = aluno["responsavel"] or aluno["nome"]
        mes_nome = MESES[mes - 1]
        texto = (
            f"Olá {responsavel}, passando para lembrar que o pagamento de "
            f"{aluno['nome']} referente a {mes_nome}/{ano} está pendente. "
            f"Qualquer dúvida estou à disposição!"
        )
        QApplication.clipboard().setText(texto)
        QMessageBox.information(self, "WhatsApp", "Lembrete copiado para a área de transferência.")

    def _exportar_pdf(self):
        mes = self.combo_mes.currentIndex() + 1
        ano = self.spin_ano.value()
        mes_nome = MESES[mes - 1]
        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar PDF", f"pagamentos_{mes_nome}_{ano}.pdf", "PDF (*.pdf)"
        )
        if not caminho:
            return

        from PyQt5.QtGui import QTextDocument
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(caminho)

        resumo = database.get_resumo_pagamentos(mes, ano)
        pagos = resumo["pagos"] or 0
        isentos = resumo["isentos"] or 0
        total_alunos = resumo["total_alunos"] or 0
        pendentes = total_alunos - pagos - isentos
        total_valor = resumo["total_valor"] or 0.0

        linhas_pag = ""
        for row in self._rows:
            status = row["status"] or "pendente"
            valor_txt = f"R$ {row['valor']:.2f}" if row["valor"] else "—"
            data_pag = row["data_pagamento"] or ""
            if data_pag:
                partes = data_pag.split("-")
                data_pag = f"{partes[2]}/{partes[1]}/{partes[0]}"
            linhas_pag += (
                f"<tr>"
                f"<td>{row['nome']}</td>"
                f"<td>{status.capitalize()}</td>"
                f"<td>{valor_txt}</td>"
                f"<td>{data_pag}</td>"
                f"<td>{row['observacao'] or ''}</td>"
                f"</tr>"
            )

        freq_mes = database.get_frequencia_mes_todos(mes, ano)
        linhas_freq = ""
        for r in freq_mes:
            data_str = r["data"]
            partes = data_str.split("-")
            data_fmt = f"{partes[2]}/{partes[1]}/{partes[0]}"
            linhas_freq += (
                f"<tr>"
                f"<td>{r['aluno_nome']}</td>"
                f"<td>{data_fmt}</td>"
                f"<td>{r['status'].capitalize()}</td>"
                f"</tr>"
            )

        html = f"""
        <h2>Relatório de Pagamentos — {mes_nome}/{ano}</h2>
        <p>
            <b>Total alunos:</b> {total_alunos} &nbsp;|&nbsp;
            <b>Pagos:</b> {pagos} &nbsp;|&nbsp;
            <b>Pendentes:</b> {pendentes} &nbsp;|&nbsp;
            <b>Isentos:</b> {isentos} &nbsp;|&nbsp;
            <b>Total arrecadado:</b> R$ {total_valor:,.2f}
        </p>
        <table border="1" cellspacing="0" cellpadding="4" width="100%">
            <tr><th>Aluno</th><th>Status</th><th>Valor</th><th>Data Pag.</th><th>Observação</th></tr>
            {linhas_pag}
        </table>
        {'<h3>Frequência do Mês</h3><table border="1" cellspacing="0" cellpadding="4" width="100%"><tr><th>Aluno</th><th>Data</th><th>Status</th></tr>' + linhas_freq + '</table>' if linhas_freq else ''}
        """

        doc = QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

    def _item(self, texto):
        item = QTableWidgetItem(str(texto))
        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
        return item


class PagamentoDialog(QDialog):
    def __init__(self, parent=None, dados=None, mes=1, ano=2024):
        super().__init__(parent)
        mes_nome = MESES[mes - 1]
        nome = dados["nome"] if dados else "—"
        self.setWindowTitle(f"Pagamento — {nome} — {mes_nome}/{ano}")
        self.setMinimumWidth(380)
        self.setModal(True)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        self.combo_status = QComboBox()
        for s in STATUS_OPCOES:
            self.combo_status.addItem(s.capitalize(), userData=s)
        status_atual = dados["status"] if dados and dados["status"] else "pendente"
        idx = STATUS_OPCOES.index(status_atual) if status_atual in STATUS_OPCOES else 0
        self.combo_status.setCurrentIndex(idx)

        self.spin_valor = QDoubleSpinBox()
        self.spin_valor.setRange(0, 9999.99)
        self.spin_valor.setDecimals(2)
        self.spin_valor.setPrefix("R$ ")
        if dados and dados["valor"]:
            self.spin_valor.setValue(dados["valor"])

        self.data_pag = QDateEdit()
        self.data_pag.setCalendarPopup(True)
        self.data_pag.setDisplayFormat("dd/MM/yyyy")
        if dados and dados["data_pagamento"]:
            parts = dados["data_pagamento"].split("-")
            self.data_pag.setDate(QDate(int(parts[0]), int(parts[1]), int(parts[2])))
        else:
            self.data_pag.setDate(QDate.currentDate())

        self.observacao = QTextEdit()
        self.observacao.setFixedHeight(60)
        if dados and dados["observacao"]:
            self.observacao.setPlainText(dados["observacao"])

        form.addRow("Status", self.combo_status)
        form.addRow("Valor", self.spin_valor)
        form.addRow("Data pagamento", self.data_pag)
        form.addRow("Observação", self.observacao)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addLayout(form)
        layout.addWidget(buttons)

    def resultado(self):
        status = self.combo_status.currentData()
        valor = self.spin_valor.value() if self.spin_valor.value() > 0 else None
        data_pag = self.data_pag.date().toString("yyyy-MM-dd") if status == "pago" else None
        return {
            "valor": valor,
            "status": status,
            "data_pagamento": data_pag,
            "observacao": self.observacao.toPlainText().strip() or None,
        }
