from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QDialogButtonBox, QFrame, QTextEdit, QButtonGroup,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import database

STATUS_CONFIG = {
    "presente":  {"label": "Presente",  "cor": "#a6e3a1", "texto": "#1e1e2e"},
    "falta":     {"label": "Falta",     "cor": "#f38ba8", "texto": "#1e1e2e"},
    "cancelada": {"label": "Cancelada", "cor": "#fab387", "texto": "#1e1e2e"},
}

BTN_BASE = """
    QPushButton {{
        border: 2px solid {cor};
        border-radius: 6px;
        padding: 10px 16px;
        font-size: 12px;
        font-weight: bold;
        color: {cor};
        background: transparent;
        min-width: 90px;
    }}
    QPushButton:checked {{
        background: {cor};
        color: {texto};
    }}
    QPushButton:hover:!checked {{
        background: {cor}33;
    }}
"""


class FrequenciaDialog(QDialog):
    def __init__(self, parent=None, aula_id=None, data_str=None, aluno_nome=None):
        super().__init__(parent)
        self.aula_id = aula_id
        self.data_str = data_str
        self.setWindowTitle("Marcar Frequência")
        self.setMinimumWidth(340)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        # Info
        data_fmt = "/".join(reversed(data_str.split("-"))) if data_str else ""
        info = QLabel(f"<b>{aluno_nome}</b><br>{data_fmt}")
        info.setAlignment(Qt.AlignCenter)
        info.setFont(QFont("Segoe UI", 11))
        layout.addWidget(info)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        layout.addWidget(sep)

        # Botões de status com borda colorida
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self._btns = {}
        for key, cfg in STATUS_CONFIG.items():
            btn = QPushButton(cfg["label"])
            btn.setCheckable(True)
            btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
            btn.setStyleSheet(BTN_BASE.format(cor=cfg["cor"], texto=cfg["texto"]))
            btn.clicked.connect(lambda checked, k=key: self._selecionar(k))
            btn_row.addWidget(btn)
            self._btns[key] = btn

        layout.addLayout(btn_row)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        layout.addWidget(sep2)

        self.observacao = QTextEdit()
        self.observacao.setFixedHeight(60)
        self.observacao.setPlaceholderText("Observações sobre esta sessão...")
        layout.addWidget(self.observacao)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(self._salvar)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # Pré-seleciona status existente
        freq = database.get_frequencia(aula_id, data_str)
        if freq:
            self._selecionar(freq["status"])
            if freq["observacao"]:
                self.observacao.setPlainText(freq["observacao"])
        else:
            self._selecionar("presente")

    def _selecionar(self, status):
        self._status_selecionado = status
        for key, btn in self._btns.items():
            btn.setChecked(key == status)

    def _salvar(self):
        status = getattr(self, "_status_selecionado", "presente")
        observacao = self.observacao.toPlainText().strip() or None
        database.upsert_frequencia(self.aula_id, self.data_str, status, observacao)
        self.accept()
