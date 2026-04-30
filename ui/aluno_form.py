from PyQt5.QtWidgets import (
    QDialog, QFormLayout, QLineEdit, QSpinBox, QTextEdit,
    QDialogButtonBox, QVBoxLayout, QHBoxLayout, QLabel,
    QMessageBox, QPushButton, QFileDialog, QCheckBox, QDateEdit,
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QPixmap
import database


class AlunoFormDialog(QDialog):
    def __init__(self, parent=None, aluno_id=None):
        super().__init__(parent)
        self.aluno_id = aluno_id
        self._foto_caminho = None
        self.setWindowTitle("Novo Aluno" if aluno_id is None else "Editar Aluno")
        self.setMinimumWidth(460)
        self.setModal(True)

        layout = QVBoxLayout(self)

        # Layout principal: foto à esquerda, campos à direita
        topo = QHBoxLayout()

        # Painel de foto
        foto_panel = QVBoxLayout()
        foto_panel.setAlignment(Qt.AlignTop | Qt.AlignHCenter)

        self.foto_preview = QLabel()
        self.foto_preview.setFixedSize(120, 120)
        self.foto_preview.setAlignment(Qt.AlignCenter)
        self.foto_preview.setStyleSheet(
            "border: 2px dashed #555; background: #2a2a3e; color: #888;"
        )
        self.foto_preview.setText("Sem foto")

        btn_foto = QPushButton("Escolher Foto")
        btn_foto.setFixedWidth(120)
        btn_foto.clicked.connect(self._escolher_foto)

        btn_remover = QPushButton("Remover")
        btn_remover.setFixedWidth(120)
        btn_remover.clicked.connect(self._remover_foto)

        foto_panel.addWidget(self.foto_preview)
        foto_panel.addWidget(btn_foto)
        foto_panel.addWidget(btn_remover)
        foto_panel.addStretch()

        # Formulário
        form = QFormLayout()
        form.setSpacing(10)

        self.nome = QLineEdit()
        self.nome.setPlaceholderText("Nome completo")

        self.idade = QSpinBox()
        self.idade.setRange(0, 99)
        self.idade.setSpecialValueText("—")

        self.responsavel = QLineEdit()
        self.responsavel.setPlaceholderText("Nome do responsável")

        self.telefone = QLineEdit()
        self.telefone.setPlaceholderText("(00) 00000-0000")

        self.diagnostico = QLineEdit()
        self.diagnostico.setPlaceholderText("CID ou descrição livre")

        self.observacoes = QTextEdit()
        self.observacoes.setFixedHeight(80)
        self.observacoes.setPlaceholderText("Observações gerais...")

        # Data de nascimento (opcional)
        nasc_layout = QHBoxLayout()
        self.chk_nascimento = QCheckBox("Informar")
        self.chk_nascimento.setStyleSheet(
            "QCheckBox { border: 2px solid #89b4fa; border-radius: 5px; padding: 4px 8px; }"
        )
        self.data_nascimento = QDateEdit()
        self.data_nascimento.setCalendarPopup(True)
        self.data_nascimento.setDisplayFormat("dd/MM/yyyy")
        self.data_nascimento.setDate(QDate.currentDate())
        self.data_nascimento.setEnabled(False)
        self.chk_nascimento.toggled.connect(self.data_nascimento.setEnabled)
        nasc_layout.addWidget(self.chk_nascimento)
        nasc_layout.addWidget(self.data_nascimento)
        nasc_layout.addStretch()

        form.addRow("Nome *", self.nome)
        form.addRow("Idade", self.idade)
        form.addRow("Nascimento", nasc_layout)
        form.addRow("Responsável", self.responsavel)
        form.addRow("Telefone", self.telefone)
        form.addRow("Diagnóstico", self.diagnostico)
        form.addRow("Observações", self.observacoes)

        topo.addLayout(foto_panel)
        topo.addSpacing(16)
        topo.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(self._salvar)
        buttons.rejected.connect(self.reject)

        layout.addLayout(topo)
        layout.addSpacing(8)
        layout.addWidget(buttons)

        if aluno_id is not None:
            self._preencher()

    def _escolher_foto(self):
        caminho, _ = QFileDialog.getOpenFileName(
            self,
            "Selecionar Foto",
            "",
            "Imagens (*.png *.jpg *.jpeg *.bmp *.gif)",
        )
        if caminho:
            self._foto_caminho = caminho
            self._mostrar_preview(caminho)

    def _remover_foto(self):
        self._foto_caminho = ""
        self.foto_preview.setPixmap(QPixmap())
        self.foto_preview.setText("Sem foto")

    def _mostrar_preview(self, caminho):
        if not caminho:
            return
        pix = QPixmap(caminho)
        if not pix.isNull():
            self.foto_preview.setPixmap(
                pix.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
            self.foto_preview.setText("")

    def _preencher(self):
        aluno = database.get_aluno(self.aluno_id)
        if not aluno:
            return
        self.nome.setText(aluno["nome"] or "")
        self.idade.setValue(aluno["idade"] or 0)
        if aluno["data_nascimento"]:
            partes = aluno["data_nascimento"].split("-")
            self.data_nascimento.setDate(QDate(int(partes[0]), int(partes[1]), int(partes[2])))
            self.chk_nascimento.setChecked(True)
        self.responsavel.setText(aluno["responsavel"] or "")
        self.telefone.setText(aluno["telefone"] or "")
        self.diagnostico.setText(aluno["diagnostico"] or "")
        self.observacoes.setPlainText(aluno["observacoes"] or "")

        foto = aluno["foto_caminho"] if "foto_caminho" in aluno.keys() else None
        if foto:
            self._foto_caminho = foto
            self._mostrar_preview(foto)

    def _salvar(self):
        nome = self.nome.text().strip()
        if not nome:
            QMessageBox.warning(self, "Campo obrigatório", "O nome do aluno é obrigatório.")
            self.nome.setFocus()
            return

        # Se _foto_caminho for None (não alterado) e estamos editando, preserva o valor do banco
        foto = self._foto_caminho
        if foto is None and self.aluno_id is not None:
            aluno = database.get_aluno(self.aluno_id)
            foto = aluno["foto_caminho"] if aluno and "foto_caminho" in aluno.keys() else None

        data_nasc = None
        if self.chk_nascimento.isChecked():
            data_nasc = self.data_nascimento.date().toString("yyyy-MM-dd")

        dados = {
            "nome": nome,
            "idade": self.idade.value() if self.idade.value() > 0 else None,
            "data_nascimento": data_nasc,
            "responsavel": self.responsavel.text().strip() or None,
            "telefone": self.telefone.text().strip() or None,
            "diagnostico": self.diagnostico.text().strip() or None,
            "observacoes": self.observacoes.toPlainText().strip() or None,
            "foto_caminho": foto or None,
        }

        if self.aluno_id is None:
            database.insert_aluno(dados)
        else:
            database.update_aluno(self.aluno_id, dados)

        self.accept()
