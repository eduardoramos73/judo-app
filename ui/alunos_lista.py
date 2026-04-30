from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QLabel, QMessageBox, QHeaderView,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
import database
from ui.aluno_form import AlunoFormDialog
from ui.ficha_aluno import FichaAlunoDialog, FotoCircular


class AlunosListaWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Cabeçalho
        titulo = QLabel("Alunos Cadastrados")
        titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))

        # Barra de busca + botão novo
        barra = QHBoxLayout()
        self.busca = QLineEdit()
        self.busca.setPlaceholderText("Buscar por nome, responsável ou diagnóstico...")
        self.busca.textChanged.connect(self._filtrar)
        self.busca.setFixedHeight(32)

        btn_novo = QPushButton("+ Novo Aluno")
        btn_novo.setFixedHeight(32)
        btn_novo.clicked.connect(self._novo)
        barra.addWidget(self.busca)
        barra.addWidget(btn_novo)

        # Tabela
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(6)
        self.tabela.setHorizontalHeaderLabels(["Foto", "Nome", "Idade", "Responsável", "Telefone", "Diagnóstico"])
        self.tabela.setColumnWidth(0, 54)
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.verticalHeader().setDefaultSectionSize(48)
        self.tabela.doubleClicked.connect(self._editar)

        # Botões de ação
        acoes = QHBoxLayout()
        acoes.addStretch()
        btn_ficha = QPushButton("Ver Ficha")
        btn_ficha.setFixedWidth(100)
        btn_ficha.clicked.connect(self._ver_ficha)
        btn_editar = QPushButton("Editar")
        btn_editar.setFixedWidth(100)
        btn_editar.clicked.connect(self._editar)
        btn_excluir = QPushButton("Excluir")
        btn_excluir.setFixedWidth(100)
        btn_excluir.setStyleSheet("QPushButton { color: #e06c75; }")
        btn_excluir.clicked.connect(self._excluir)
        acoes.addWidget(btn_ficha)
        acoes.addWidget(btn_editar)
        acoes.addWidget(btn_excluir)

        layout.addWidget(titulo)
        layout.addLayout(barra)
        layout.addWidget(self.tabela)
        layout.addLayout(acoes)

        self._todos_alunos = []
        self._carregar()

    def _carregar(self):
        self._todos_alunos = database.get_all_alunos()
        self._preencher_tabela(self._todos_alunos)

    def _preencher_tabela(self, alunos):
        self.tabela.setRowCount(0)
        for aluno in alunos:
            row = self.tabela.rowCount()
            self.tabela.insertRow(row)

            # Miniatura circular
            iniciais = "".join(p[0].upper() for p in aluno["nome"].split()[:2])
            foto_widget = FotoCircular(size=36, iniciais=iniciais)
            foto_caminho = aluno["foto_caminho"] if "foto_caminho" in aluno.keys() else None
            if foto_caminho:
                foto_widget.set_foto(foto_caminho)
            container = QWidget()
            cl = QHBoxLayout(container)
            cl.setContentsMargins(4, 0, 4, 0)
            cl.setAlignment(Qt.AlignCenter)
            cl.addWidget(foto_widget)
            self.tabela.setCellWidget(row, 0, container)

            nome_item = self._item(aluno["nome"])
            nome_item.setData(Qt.UserRole, aluno["id"])
            self.tabela.setItem(row, 1, nome_item)
            self.tabela.setItem(row, 2, self._item(str(aluno["idade"]) if aluno["idade"] else "—"))
            self.tabela.setItem(row, 3, self._item(aluno["responsavel"] or ""))
            self.tabela.setItem(row, 4, self._item(aluno["telefone"] or ""))
            self.tabela.setItem(row, 5, self._item(aluno["diagnostico"] or ""))

    def _item(self, texto):
        item = QTableWidgetItem(texto)
        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
        return item

    def _filtrar(self, texto):
        texto = texto.lower()
        filtrados = [
            a for a in self._todos_alunos
            if texto in (a["nome"] or "").lower()
            or texto in (a["responsavel"] or "").lower()
            or texto in (a["diagnostico"] or "").lower()
            or texto in (a["telefone"] or "").lower()
        ]
        self._preencher_tabela(filtrados)

    def _aluno_id_selecionado(self):
        row = self.tabela.currentRow()
        if row < 0:
            return None
        item = self.tabela.item(row, 1)
        return item.data(Qt.UserRole) if item else None

    def _ver_ficha(self):
        aluno_id = self._aluno_id_selecionado()
        if aluno_id is None:
            QMessageBox.information(self, "Selecione", "Selecione um aluno para ver a ficha.")
            return
        dlg = FichaAlunoDialog(self, aluno_id=aluno_id)
        dlg.exec_()

    def _novo(self):
        dlg = AlunoFormDialog(self)
        if dlg.exec_() == AlunoFormDialog.Accepted:
            self._carregar()

    def _editar(self):
        aluno_id = self._aluno_id_selecionado()
        if aluno_id is None:
            QMessageBox.information(self, "Selecione", "Selecione um aluno para editar.")
            return
        dlg = AlunoFormDialog(self, aluno_id=aluno_id)
        if dlg.exec_() == AlunoFormDialog.Accepted:
            self._carregar()

    def _excluir(self):
        aluno_id = self._aluno_id_selecionado()
        if aluno_id is None:
            QMessageBox.information(self, "Selecione", "Selecione um aluno para excluir.")
            return
        row = self.tabela.currentRow()
        nome = self.tabela.item(row, 1).text()
        resp = QMessageBox.question(
            self,
            "Confirmar exclusão",
            f'Excluir o aluno "{nome}"?\nTodas as aulas e registros de frequência serão removidos.',
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            database.delete_aluno(aluno_id)
            self._carregar()
