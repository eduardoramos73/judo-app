from datetime import date
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QDialogButtonBox,
    QPushButton, QFileDialog, QTabWidget, QWidget, QTextEdit,
    QMessageBox, QLineEdit, QDateEdit, QMenu,
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QPixmap, QColor, QPainter, QPainterPath
from PyQt5.QtPrintSupport import QPrinter
import database

MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
         "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]

STATUS_PAG_COR = {
    "pago":     "#a6e3a1",
    "pendente": "#f9e2af",
    "atrasado": "#f38ba8",
    "isento":   "#89dceb",
}

STATUS_COR = {
    "presente": "#a6e3a1",
    "falta": "#f38ba8",
    "cancelada": "#fab387",
}


class FotoCircular(QLabel):
    def __init__(self, size=100, iniciais="?", parent=None):
        super().__init__(parent)
        self._size = size
        self._iniciais = iniciais
        self._pix = None
        self.setFixedSize(size, size)

    def set_foto(self, caminho):
        pix = QPixmap(caminho)
        if not pix.isNull():
            self._pix = pix.scaled(self._size, self._size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addEllipse(0, 0, self._size, self._size)
        p.setClipPath(path)
        if self._pix:
            x = (self._size - self._pix.width()) // 2
            y = (self._size - self._pix.height()) // 2
            p.drawPixmap(x, y, self._pix)
        else:
            p.fillPath(path, QColor("#313244"))
            p.setPen(QColor("#89b4fa"))
            p.setFont(QFont("Segoe UI", self._size // 4, QFont.Bold))
            p.drawText(self.rect(), Qt.AlignCenter, self._iniciais)
        p.end()


class FichaAlunoDialog(QDialog):
    def __init__(self, parent=None, aluno_id=None):
        super().__init__(parent)
        self.setWindowTitle("Ficha do Aluno")
        self.setMinimumSize(720, 560)
        self.setModal(True)

        self._aluno_id = aluno_id
        self._aluno = database.get_aluno(aluno_id)
        aluno = self._aluno
        historico = database.get_historico_aluno(aluno_id)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        # ── Cabeçalho ──────────────────────────────────────────────────────
        cab = QHBoxLayout()
        iniciais = "".join(p[0].upper() for p in (aluno["nome"] if aluno else "?").split()[:2])
        self._foto_widget = FotoCircular(size=100, iniciais=iniciais)
        if aluno and aluno["foto_caminho"]:
            self._foto_widget.set_foto(aluno["foto_caminho"])
        cab.addWidget(self._foto_widget)
        cab.addSpacing(16)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        lbl_nome = QLabel(aluno["nome"] if aluno else "—")
        lbl_nome.setFont(QFont("Segoe UI", 14, QFont.Bold))
        info_layout.addWidget(lbl_nome)

        if aluno:
            partes_info = []
            if aluno["data_nascimento"]:
                try:
                    nasc = date.fromisoformat(aluno["data_nascimento"])
                    hoje = date.today()
                    anos = hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
                    nasc_fmt = f"{nasc.day:02d}/{nasc.month:02d}/{nasc.year}"
                    partes_info.append(f"{anos} anos ({nasc_fmt})")
                except Exception:
                    pass
            elif aluno["idade"]:
                partes_info.append(f"{aluno['idade']} anos")
            if aluno["responsavel"]:
                partes_info.append(f"Resp.: {aluno['responsavel']}")
            if partes_info:
                info_layout.addWidget(QLabel("  |  ".join(partes_info)))
            if aluno["diagnostico"]:
                info_layout.addWidget(QLabel(f"Diagnóstico: {aluno['diagnostico']}"))

        info_layout.addStretch()
        cab.addLayout(info_layout)
        cab.addStretch()
        layout.addLayout(cab)

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        layout.addWidget(sep)

        # ── Resumo ──────────────────────────────────────────────────────────
        presentes = sum(1 for r in historico if r["status"] == "presente")
        faltas = sum(1 for r in historico if r["status"] == "falta")
        canceladas = sum(1 for r in historico if r["status"] == "cancelada")
        total_validos = presentes + faltas
        pct = f"{presentes / total_validos * 100:.0f}%" if total_validos > 0 else "—"

        resumo = QLabel(
            f"Total: <b>{len(historico)}</b>  |  "
            f"Presentes: <b>{presentes}</b>  |  "
            f"Faltas: <b>{faltas}</b>  |  "
            f"Canceladas: <b>{canceladas}</b>  |  "
            f"% Presença: <b>{pct}</b>"
        )
        resumo.setFont(QFont("Segoe UI", 10))
        layout.addWidget(resumo)

        # ── Abas ────────────────────────────────────────────────────────────
        tabs = QTabWidget()
        tabs.addTab(self._aba_frequencia(historico), "Frequência")
        tabs.addTab(self._aba_anotacoes(), "Anotações")
        tabs.addTab(self._aba_pagamentos(), "Pagamentos")
        tabs.addTab(self._aba_graduacoes(), "Graduações")
        tabs.addTab(self._aba_evolucao(), "Evolução Técnica")
        tabs.addTab(self._aba_objetivos(), "Objetivos")
        layout.addWidget(tabs)

        # ── Botões ──────────────────────────────────────────────────────────
        btn_pdf = QPushButton("Ficha Completa PDF")
        btn_pdf.clicked.connect(lambda: self._exportar_pdf(aluno, historico, presentes, faltas, canceladas, pct))

        btn_resp = QPushButton("Relatório p/ Responsável")
        btn_resp.clicked.connect(lambda: self._relatorio_responsavel(aluno, historico, presentes, faltas))

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.button(QDialogButtonBox.Close).setText("Fechar")
        buttons.rejected.connect(self.reject)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(btn_pdf)
        btn_layout.addWidget(btn_resp)
        btn_layout.addStretch()
        btn_layout.addWidget(buttons)
        layout.addLayout(btn_layout)

    # ── Aba Frequência ───────────────────────────────────────────────────────

    def _aba_frequencia(self, historico):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 8, 0, 0)

        tabela = QTableWidget()
        tabela.setColumnCount(4)
        tabela.setHorizontalHeaderLabels(["Data", "Horário", "Status", "Observação"])
        tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        tabela.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        tabela.setAlternatingRowColors(True)
        tabela.verticalHeader().setVisible(False)

        for row_data in historico:
            r = tabela.rowCount()
            tabela.insertRow(r)
            partes = row_data["data"].split("-")
            data_fmt = f"{partes[2]}/{partes[1]}/{partes[0]}"
            hora_fim_txt = f"–{row_data['hora_fim']}" if row_data["hora_fim"] else ""
            tabela.setItem(r, 0, self._item(data_fmt))
            tabela.setItem(r, 1, self._item(f"{row_data['hora_inicio']}{hora_fim_txt}"))
            status_item = self._item(row_data["status"].capitalize())
            cor = STATUS_COR.get(row_data["status"])
            if cor:
                status_item.setBackground(QColor(cor))
            tabela.setItem(r, 2, status_item)
            tabela.setItem(r, 3, self._item(row_data["observacao"] or ""))

        layout.addWidget(tabela)
        return widget

    # ── Aba Anotações ────────────────────────────────────────────────────────

    def _aba_anotacoes(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(8)

        # Barra de ações
        barra = QHBoxLayout()
        btn_nova = QPushButton("Nova Anotação")
        btn_nova.clicked.connect(self._nova_anotacao)
        self._btn_editar = QPushButton("Editar")
        self._btn_editar.clicked.connect(self._editar_anotacao)
        self._btn_excluir = QPushButton("Excluir")
        self._btn_excluir.clicked.connect(self._excluir_anotacao)
        barra.addWidget(btn_nova)
        barra.addWidget(self._btn_editar)
        barra.addWidget(self._btn_excluir)
        barra.addStretch()
        layout.addLayout(barra)

        # Tabela de anotações
        self._tabela_anot = QTableWidget()
        self._tabela_anot.setColumnCount(2)
        self._tabela_anot.setHorizontalHeaderLabels(["Data", "Anotação"])
        self._tabela_anot.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self._tabela_anot.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._tabela_anot.setEditTriggers(QTableWidget.NoEditTriggers)
        self._tabela_anot.setAlternatingRowColors(True)
        self._tabela_anot.setSelectionBehavior(QTableWidget.SelectRows)
        self._tabela_anot.verticalHeader().setVisible(False)
        self._tabela_anot.doubleClicked.connect(self._editar_anotacao)
        layout.addWidget(self._tabela_anot)

        self._carregar_anotacoes()
        return widget

    def _carregar_anotacoes(self):
        self._anotacoes = database.get_anotacoes_aluno(self._aluno_id)
        self._tabela_anot.setRowCount(0)
        for anot in self._anotacoes:
            r = self._tabela_anot.rowCount()
            self._tabela_anot.insertRow(r)
            partes = anot["data"].split("-")
            data_fmt = f"{partes[2]}/{partes[1]}/{partes[0]}"
            self._tabela_anot.setItem(r, 0, self._item(data_fmt))
            item_txt = QTableWidgetItem(anot["texto"])
            item_txt.setFlags(item_txt.flags() & ~Qt.ItemIsEditable)
            self._tabela_anot.setItem(r, 1, item_txt)

    def _nova_anotacao(self):
        dlg = AnotacaoDialog(self)
        if dlg.exec_():
            database.insert_anotacao(self._aluno_id, date.today().isoformat(), dlg.texto())
            self._carregar_anotacoes()

    def _editar_anotacao(self):
        row = self._tabela_anot.currentRow()
        if row < 0 or row >= len(self._anotacoes):
            return
        anot = self._anotacoes[row]
        dlg = AnotacaoDialog(self, texto_inicial=anot["texto"])
        if dlg.exec_():
            database.update_anotacao(anot["id"], dlg.texto())
            self._carregar_anotacoes()

    def _excluir_anotacao(self):
        row = self._tabela_anot.currentRow()
        if row < 0 or row >= len(self._anotacoes):
            return
        anot = self._anotacoes[row]
        resp = QMessageBox.question(
            self, "Excluir Anotação",
            "Tem certeza que deseja excluir esta anotação?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            database.delete_anotacao(anot["id"])
            self._carregar_anotacoes()

    # ── Aba Pagamentos ───────────────────────────────────────────────────────

    def _aba_pagamentos(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 8, 0, 0)

        tabela = QTableWidget()
        tabela.setColumnCount(4)
        tabela.setHorizontalHeaderLabels(["Mês/Ano", "Status", "Valor (R$)", "Data Pagamento"])
        tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        tabela.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        tabela.setAlternatingRowColors(True)
        tabela.verticalHeader().setVisible(False)

        historico_pag = database.get_historico_pagamentos(self._aluno_id)
        for row in historico_pag:
            r = tabela.rowCount()
            tabela.insertRow(r)
            mes_nome = MESES[row["mes"] - 1] if 1 <= row["mes"] <= 12 else str(row["mes"])
            tabela.setItem(r, 0, self._item(f"{mes_nome}/{row['ano']}"))
            status = row["status"] or "pendente"
            status_item = self._item(status.capitalize())
            cor = STATUS_PAG_COR.get(status)
            if cor:
                status_item.setBackground(QColor(cor))
                status_item.setForeground(QColor("#1e1e2e"))
            tabela.setItem(r, 1, status_item)
            valor_txt = f"{row['valor']:.2f}" if row["valor"] else "—"
            tabela.setItem(r, 2, self._item(valor_txt))
            data_pag = row["data_pagamento"] or ""
            if data_pag:
                partes = data_pag.split("-")
                data_pag = f"{partes[2]}/{partes[1]}/{partes[0]}"
            tabela.setItem(r, 3, self._item(data_pag))

        layout.addWidget(tabela)
        return widget

    # ── Aba Graduações ───────────────────────────────────────────────────────

    def _aba_graduacoes(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(8)

        barra = QHBoxLayout()
        btn_nova = QPushButton("Nova Graduação")
        btn_nova.clicked.connect(self._nova_graduacao)
        self._btn_excluir_grad = QPushButton("Excluir")
        self._btn_excluir_grad.clicked.connect(self._excluir_graduacao)
        barra.addWidget(btn_nova)
        barra.addWidget(self._btn_excluir_grad)
        barra.addStretch()
        layout.addLayout(barra)

        self._tabela_grad = QTableWidget()
        self._tabela_grad.setColumnCount(3)
        self._tabela_grad.setHorizontalHeaderLabels(["Data", "Nível/Faixa", "Observação"])
        self._tabela_grad.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self._tabela_grad.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self._tabela_grad.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self._tabela_grad.setEditTriggers(QTableWidget.NoEditTriggers)
        self._tabela_grad.setAlternatingRowColors(True)
        self._tabela_grad.setSelectionBehavior(QTableWidget.SelectRows)
        self._tabela_grad.verticalHeader().setVisible(False)
        layout.addWidget(self._tabela_grad)

        self._carregar_graduacoes()
        return widget

    def _carregar_graduacoes(self):
        self._graduacoes = database.get_graduacoes(self._aluno_id)
        self._tabela_grad.setRowCount(0)
        for g in self._graduacoes:
            r = self._tabela_grad.rowCount()
            self._tabela_grad.insertRow(r)
            partes = g["data"].split("-")
            self._tabela_grad.setItem(r, 0, self._item(f"{partes[2]}/{partes[1]}/{partes[0]}"))
            self._tabela_grad.setItem(r, 1, self._item(g["nivel"]))
            self._tabela_grad.setItem(r, 2, self._item(g["observacao"] or ""))

    def _nova_graduacao(self):
        dlg = GraduacaoDialog(self)
        if dlg.exec_():
            dados = dlg.resultado()
            database.insert_graduacao(self._aluno_id, dados)
            self._carregar_graduacoes()

    def _excluir_graduacao(self):
        row = self._tabela_grad.currentRow()
        if row < 0 or row >= len(self._graduacoes):
            return
        resp = QMessageBox.question(self, "Excluir Graduação",
            "Excluir esta graduação?", QMessageBox.Yes | QMessageBox.No)
        if resp == QMessageBox.Yes:
            database.delete_graduacao(self._graduacoes[row]["id"])
            self._carregar_graduacoes()

    # ── Aba Evolução Técnica ─────────────────────────────────────────────────

    def _aba_evolucao(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(8)

        barra = QHBoxLayout()
        btn_nova = QPushButton("Nova Entrada")
        btn_nova.clicked.connect(self._nova_evolucao)
        self._btn_editar_evol = QPushButton("Editar")
        self._btn_editar_evol.clicked.connect(self._editar_evolucao)
        self._btn_excluir_evol = QPushButton("Excluir")
        self._btn_excluir_evol.clicked.connect(self._excluir_evolucao)
        barra.addWidget(btn_nova)
        barra.addWidget(self._btn_editar_evol)
        barra.addWidget(self._btn_excluir_evol)
        barra.addStretch()
        layout.addLayout(barra)

        self._tabela_evol = QTableWidget()
        self._tabela_evol.setColumnCount(2)
        self._tabela_evol.setHorizontalHeaderLabels(["Data", "Evolução"])
        self._tabela_evol.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self._tabela_evol.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._tabela_evol.setEditTriggers(QTableWidget.NoEditTriggers)
        self._tabela_evol.setAlternatingRowColors(True)
        self._tabela_evol.setSelectionBehavior(QTableWidget.SelectRows)
        self._tabela_evol.verticalHeader().setVisible(False)
        self._tabela_evol.doubleClicked.connect(self._editar_evolucao)
        layout.addWidget(self._tabela_evol)

        self._carregar_evolucao()
        return widget

    def _carregar_evolucao(self):
        self._evolucoes = database.get_evolucao(self._aluno_id)
        self._tabela_evol.setRowCount(0)
        for e in self._evolucoes:
            r = self._tabela_evol.rowCount()
            self._tabela_evol.insertRow(r)
            partes = e["data"].split("-")
            self._tabela_evol.setItem(r, 0, self._item(f"{partes[2]}/{partes[1]}/{partes[0]}"))
            item = QTableWidgetItem(e["texto"])
            item.setFlags(item.flags() & ~Qt.ItemIsEditable)
            self._tabela_evol.setItem(r, 1, item)

    def _nova_evolucao(self):
        dlg = AnotacaoDialog(self, titulo="Evolução Técnica")
        if dlg.exec_():
            database.insert_evolucao(self._aluno_id, date.today().isoformat(), dlg.texto())
            self._carregar_evolucao()

    def _editar_evolucao(self):
        row = self._tabela_evol.currentRow()
        if row < 0 or row >= len(self._evolucoes):
            return
        e = self._evolucoes[row]
        dlg = AnotacaoDialog(self, texto_inicial=e["texto"], titulo="Evolução Técnica")
        if dlg.exec_():
            database.update_evolucao(e["id"], dlg.texto())
            self._carregar_evolucao()

    def _excluir_evolucao(self):
        row = self._tabela_evol.currentRow()
        if row < 0 or row >= len(self._evolucoes):
            return
        resp = QMessageBox.question(self, "Excluir Evolução",
            "Excluir esta entrada?", QMessageBox.Yes | QMessageBox.No)
        if resp == QMessageBox.Yes:
            database.delete_evolucao(self._evolucoes[row]["id"])
            self._carregar_evolucao()

    # ── Aba Objetivos ────────────────────────────────────────────────────────

    def _aba_objetivos(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(8)

        barra = QHBoxLayout()
        btn_novo = QPushButton("Novo Objetivo")
        btn_novo.clicked.connect(self._novo_objetivo)
        self._btn_concluir_obj = QPushButton("Concluir")
        self._btn_concluir_obj.clicked.connect(self._concluir_objetivo)
        self._btn_excluir_obj = QPushButton("Excluir")
        self._btn_excluir_obj.clicked.connect(self._excluir_objetivo)
        barra.addWidget(btn_novo)
        barra.addWidget(self._btn_concluir_obj)
        barra.addWidget(self._btn_excluir_obj)
        barra.addStretch()
        layout.addLayout(barra)

        self._tabela_obj = QTableWidget()
        self._tabela_obj.setColumnCount(3)
        self._tabela_obj.setHorizontalHeaderLabels(["Objetivo", "Status", "Criado em"])
        self._tabela_obj.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self._tabela_obj.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self._tabela_obj.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self._tabela_obj.setEditTriggers(QTableWidget.NoEditTriggers)
        self._tabela_obj.setAlternatingRowColors(True)
        self._tabela_obj.setSelectionBehavior(QTableWidget.SelectRows)
        self._tabela_obj.verticalHeader().setVisible(False)
        self._tabela_obj.setContextMenuPolicy(Qt.CustomContextMenu)
        self._tabela_obj.customContextMenuRequested.connect(self._menu_objetivo)
        layout.addWidget(self._tabela_obj)

        self._carregar_objetivos()
        return widget

    def _carregar_objetivos(self):
        self._objetivos = database.get_objetivos(self._aluno_id)
        self._tabela_obj.setRowCount(0)
        for o in self._objetivos:
            r = self._tabela_obj.rowCount()
            self._tabela_obj.insertRow(r)
            self._tabela_obj.setItem(r, 0, self._item(o["descricao"]))
            status_item = self._item(o["status"].capitalize())
            if o["status"] == "concluído":
                status_item.setBackground(QColor("#a6e3a1"))
                status_item.setForeground(QColor("#1e1e2e"))
            self._tabela_obj.setItem(r, 1, status_item)
            partes = o["criado_em"].split("-")
            self._tabela_obj.setItem(r, 2, self._item(f"{partes[2]}/{partes[1]}/{partes[0]}"))

    def _novo_objetivo(self):
        dlg = ObjetivoDialog(self)
        if dlg.exec_():
            database.insert_objetivo(self._aluno_id, dlg.texto(), date.today().isoformat())
            self._carregar_objetivos()

    def _concluir_objetivo(self):
        row = self._tabela_obj.currentRow()
        if row < 0 or row >= len(self._objetivos):
            return
        database.update_objetivo_status(self._objetivos[row]["id"], "concluído")
        self._carregar_objetivos()

    def _excluir_objetivo(self):
        row = self._tabela_obj.currentRow()
        if row < 0 or row >= len(self._objetivos):
            return
        resp = QMessageBox.question(self, "Excluir Objetivo",
            "Excluir este objetivo?", QMessageBox.Yes | QMessageBox.No)
        if resp == QMessageBox.Yes:
            database.delete_objetivo(self._objetivos[row]["id"])
            self._carregar_objetivos()

    def _menu_objetivo(self, pos):
        row = self._tabela_obj.rowAt(pos.y())
        if row < 0 or row >= len(self._objetivos):
            return
        menu = QMenu(self)
        menu.addAction("Marcar como concluído").triggered.connect(
            lambda: (database.update_objetivo_status(self._objetivos[row]["id"], "concluído"),
                     self._carregar_objetivos()))
        menu.exec_(self._tabela_obj.mapToGlobal(pos))

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _item(self, texto):
        item = QTableWidgetItem(str(texto))
        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
        return item

    def _exportar_pdf(self, aluno, historico, presentes, faltas, canceladas, pct):
        from PyQt5.QtGui import QTextDocument
        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar PDF", f"ficha_{aluno['nome'].replace(' ', '_')}.pdf", "PDF (*.pdf)"
        )
        if not caminho:
            return

        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(caminho)

        nasc_txt = ""
        if aluno["data_nascimento"]:
            try:
                nasc = date.fromisoformat(aluno["data_nascimento"])
                hoje = date.today()
                anos = hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
                nasc_txt = f"<br>Nascimento: {nasc.day:02d}/{nasc.month:02d}/{nasc.year} ({anos} anos)"
            except Exception:
                pass
        elif aluno["idade"]:
            nasc_txt = f"<br>Idade: {aluno['idade']} anos"

        linhas_hist = "".join(
            f"<tr>"
            f"<td>{'/'.join(reversed(r['data'].split('-')))}</td>"
            f"<td>{r['hora_inicio']}{'–'+r['hora_fim'] if r['hora_fim'] else ''}</td>"
            f"<td>{r['status'].capitalize()}</td>"
            f"<td>{r['observacao'] or ''}</td>"
            f"</tr>"
            for r in historico
        )

        # Graduações
        graduacoes = database.get_graduacoes(self._aluno_id)
        secao_grad = ""
        if graduacoes:
            linhas_grad = "".join(
                f"<tr><td>{'/'.join(reversed(g['data'].split('-')))}</td>"
                f"<td>{g['nivel']}</td><td>{g['observacao'] or ''}</td></tr>"
                for g in graduacoes
            )
            secao_grad = f"""
            <h3>Graduações</h3>
            <table border="1" cellspacing="0" cellpadding="4" width="100%">
                <tr><th>Data</th><th>Nível/Faixa</th><th>Observação</th></tr>
                {linhas_grad}
            </table>
            """

        # Evolução técnica
        evolucoes = database.get_evolucao(self._aluno_id)
        secao_evol = ""
        if evolucoes:
            linhas_evol = "".join(
                f"<tr><td>{'/'.join(reversed(e['data'].split('-')))}</td><td>{e['texto']}</td></tr>"
                for e in evolucoes
            )
            secao_evol = f"""
            <h3>Evolução Técnica</h3>
            <table border="1" cellspacing="0" cellpadding="4" width="100%">
                <tr><th>Data</th><th>Registro</th></tr>
                {linhas_evol}
            </table>
            """

        # Objetivos
        objetivos = database.get_objetivos(self._aluno_id)
        secao_obj = ""
        if objetivos:
            linhas_obj = "".join(
                f"<tr><td>{o['descricao']}</td><td>{o['status'].capitalize()}</td>"
                f"<td>{'/'.join(reversed(o['criado_em'].split('-')))}</td></tr>"
                for o in objetivos
            )
            secao_obj = f"""
            <h3>Objetivos</h3>
            <table border="1" cellspacing="0" cellpadding="4" width="100%">
                <tr><th>Objetivo</th><th>Status</th><th>Criado em</th></tr>
                {linhas_obj}
            </table>
            """

        # Pagamentos
        pagamentos = database.get_historico_pagamentos(self._aluno_id)
        secao_pag = ""
        if pagamentos:
            linhas_pag = ""
            for p in pagamentos:
                valor_txt = f"R$ {p['valor']:.2f}" if p["valor"] else "—"
                linhas_pag += (
                    f"<tr><td>{MESES[p['mes']-1]}/{p['ano']}</td>"
                    f"<td>{(p['status'] or 'pendente').capitalize()}</td>"
                    f"<td>{valor_txt}</td></tr>"
                )
            secao_pag = f"""
            <h3>Pagamentos</h3>
            <table border="1" cellspacing="0" cellpadding="4" width="100%">
                <tr><th>Mês/Ano</th><th>Status</th><th>Valor</th></tr>
                {linhas_pag}
            </table>
            """

        # Anotações
        anotacoes = database.get_anotacoes_aluno(self._aluno_id)
        secao_anot = ""
        if anotacoes:
            linhas_anot = "".join(
                f"<tr><td>{'/'.join(reversed(a['data'].split('-')))}</td><td>{a['texto']}</td></tr>"
                for a in anotacoes
            )
            secao_anot = f"""
            <h3>Anotações</h3>
            <table border="1" cellspacing="0" cellpadding="4" width="100%">
                <tr><th>Data</th><th>Anotação</th></tr>
                {linhas_anot}
            </table>
            """

        hoje_fmt = date.today().strftime("%d/%m/%Y")
        html = f"""
        <h2>Ficha Completa — {aluno['nome']}</h2>
        <p style="color:#666">Gerado em {hoje_fmt}</p>
        <p>
            <b>Responsável:</b> {aluno['responsavel'] or '—'}
            {nasc_txt}<br>
            <b>Diagnóstico:</b> {aluno['diagnostico'] or '—'}
        </p>
        <p>
            <b>Total de aulas:</b> {len(historico)} &nbsp;|&nbsp;
            <b>Presentes:</b> {presentes} &nbsp;|&nbsp;
            <b>Faltas:</b> {faltas} &nbsp;|&nbsp;
            <b>Canceladas:</b> {canceladas} &nbsp;|&nbsp;
            <b>% Presença:</b> {pct}
        </p>
        <h3>Histórico de Frequência</h3>
        <table border="1" cellspacing="0" cellpadding="4" width="100%">
            <tr><th>Data</th><th>Horário</th><th>Status</th><th>Observação</th></tr>
            {linhas_hist}
        </table>
        {secao_grad}
        {secao_evol}
        {secao_obj}
        {secao_pag}
        {secao_anot}
        """

        doc = QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

    def _relatorio_responsavel(self, aluno, historico, presentes, faltas):
        from PyQt5.QtGui import QTextDocument
        nome_arquivo = f"relatorio_{aluno['nome'].replace(' ', '_')}.pdf"
        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar Relatório", nome_arquivo, "PDF (*.pdf)"
        )
        if not caminho:
            return

        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(caminho)

        responsavel = aluno["responsavel"] or aluno["nome"]
        hoje = date.today()
        hoje_fmt = hoje.strftime("%d/%m/%Y")

        nasc_txt = ""
        if aluno["data_nascimento"]:
            try:
                nasc = date.fromisoformat(aluno["data_nascimento"])
                anos = hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
                nasc_txt = f"<br><b>Idade:</b> {anos} anos"
            except Exception:
                pass
        elif aluno["idade"]:
            nasc_txt = f"<br><b>Idade:</b> {aluno['idade']} anos"

        total_validos = presentes + faltas
        pct = f"{presentes / total_validos * 100:.0f}%" if total_validos > 0 else "—"

        # Frequência dos últimos 3 meses
        ultimos_3 = []
        for delta in range(3):
            m = hoje.month - delta
            a = hoje.year
            if m <= 0:
                m += 12
                a -= 1
            ultimos_3.append((m, a))

        linhas_freq = ""
        for m, a in ultimos_3:
            inicio = f"{a}-{m:02d}-01"
            fim = f"{a}-{m+1:02d}-01" if m < 12 else f"{a+1}-01-01"
            pr = sum(1 for r in historico if r["status"] == "presente" and inicio <= r["data"] < fim)
            fa = sum(1 for r in historico if r["status"] == "falta" and inicio <= r["data"] < fim)
            tot = pr + fa
            p = f"{pr/tot*100:.0f}%" if tot > 0 else "—"
            linhas_freq += (
                f"<tr><td>{MESES[m-1]}/{a}</td>"
                f"<td>{pr}</td><td>{fa}</td><td>{p}</td></tr>"
            )

        # Últimas 5 evoluções
        evolucoes = database.get_evolucao(self._aluno_id)[:5]
        secao_evol = ""
        if evolucoes:
            linhas_evol = "".join(
                f"<tr><td>{'/'.join(reversed(e['data'].split('-')))}</td><td>{e['texto']}</td></tr>"
                for e in evolucoes
            )
            secao_evol = f"""
            <h3>Evolução Recente</h3>
            <table border="1" cellspacing="0" cellpadding="4" width="100%">
                <tr><th>Data</th><th>Observação</th></tr>
                {linhas_evol}
            </table>
            """

        # Objetivos em andamento
        objetivos = [o for o in database.get_objetivos(self._aluno_id) if o["status"] == "em andamento"]
        secao_obj = ""
        if objetivos:
            linhas_obj = "".join(f"<li>{o['descricao']}</li>" for o in objetivos)
            secao_obj = f"<h3>Objetivos em Andamento</h3><ul>{linhas_obj}</ul>"

        html = f"""
        <h2>Relatório de Acompanhamento</h2>
        <p style="color:#666">Emitido em {hoje_fmt}</p>
        <hr>
        <p>
            <b>Aluno(a):</b> {aluno['nome']}
            {nasc_txt}<br>
            <b>Responsável:</b> {responsavel}
        </p>
        <h3>Frequência Geral</h3>
        <p>
            Total de aulas: <b>{len(historico)}</b> &nbsp;|&nbsp;
            Presentes: <b>{presentes}</b> &nbsp;|&nbsp;
            Faltas: <b>{faltas}</b> &nbsp;|&nbsp;
            % Presença: <b>{pct}</b>
        </p>
        <h3>Frequência por Mês (últimos 3 meses)</h3>
        <table border="1" cellspacing="0" cellpadding="5" width="60%">
            <tr><th>Mês</th><th>Presentes</th><th>Faltas</th><th>% Presença</th></tr>
            {linhas_freq}
        </table>
        {secao_evol}
        {secao_obj}
        <br><br>
        <p>_________________________________</p>
        <p>Assinatura do Professor</p>
        """

        doc = QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)


class AnotacaoDialog(QDialog):
    def __init__(self, parent=None, texto_inicial="", titulo="Anotação"):
        super().__init__(parent)
        self.setWindowTitle(titulo)
        self.setMinimumWidth(420)
        self.setMinimumHeight(200)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Anotação:"))

        self._editor = QTextEdit()
        self._editor.setPlainText(texto_inicial)
        self._editor.setPlaceholderText("Digite sua anotação sobre o aluno...")
        layout.addWidget(self._editor)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(self._salvar)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _salvar(self):
        if not self._editor.toPlainText().strip():
            return
        self.accept()

    def texto(self) -> str:
        return self._editor.toPlainText().strip()


class GraduacaoDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nova Graduação")
        self.setMinimumWidth(360)
        self.setModal(True)

        layout = QVBoxLayout(self)
        from PyQt5.QtWidgets import QFormLayout
        form = QFormLayout()
        form.setSpacing(10)

        self._nivel = QLineEdit()
        self._nivel.setPlaceholderText("Ex: Faixa Amarela, Kata 1...")
        form.addRow("Nível/Faixa:", self._nivel)

        self._data = QDateEdit()
        self._data.setCalendarPopup(True)
        self._data.setDisplayFormat("dd/MM/yyyy")
        self._data.setDate(QDate.currentDate())
        form.addRow("Data:", self._data)

        self._obs = QTextEdit()
        self._obs.setFixedHeight(60)
        self._obs.setPlaceholderText("Observação opcional...")
        form.addRow("Observação:", self._obs)

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(self._salvar)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _salvar(self):
        if not self._nivel.text().strip():
            return
        self.accept()

    def resultado(self):
        return {
            "nivel": self._nivel.text().strip(),
            "data": self._data.date().toString("yyyy-MM-dd"),
            "observacao": self._obs.toPlainText().strip() or None,
        }


class ObjetivoDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Novo Objetivo")
        self.setMinimumWidth(360)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Objetivo:"))

        self._editor = QTextEdit()
        self._editor.setPlaceholderText("Descreva o objetivo do aluno...")
        layout.addWidget(self._editor)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(self._salvar)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _salvar(self):
        if not self._editor.toPlainText().strip():
            return
        self.accept()

    def texto(self) -> str:
        return self._editor.toPlainText().strip()
