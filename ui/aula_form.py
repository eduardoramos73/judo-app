from PyQt5.QtWidgets import (
    QDialog, QFormLayout, QComboBox, QDateEdit, QTimeEdit,
    QCheckBox, QTextEdit, QDialogButtonBox, QVBoxLayout,
    QHBoxLayout, QWidget, QMessageBox, QLabel,
)
from PyQt5.QtCore import Qt, QDate, QTime
import database

DIAS_NOMES = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


class AulaFormDialog(QDialog):
    def __init__(self, parent=None, aula_id=None, data_inicial=None):
        super().__init__(parent)
        self.aula_id = aula_id
        self.setWindowTitle("Nova Aula" if aula_id is None else "Editar Aula")
        self.setMinimumWidth(420)
        self.setModal(True)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(10)

        # Aluno
        self.combo_aluno = QComboBox()
        self._carregar_alunos()

        # Data
        self.data = QDateEdit()
        self.data.setCalendarPopup(True)
        self.data.setDisplayFormat("dd/MM/yyyy")
        if data_inicial:
            self.data.setDate(data_inicial)
        else:
            self.data.setDate(QDate.currentDate())

        # Hora início / fim
        self.hora_inicio = QTimeEdit()
        self.hora_inicio.setDisplayFormat("HH:mm")

        self.hora_fim = QTimeEdit()
        self.hora_fim.setDisplayFormat("HH:mm")

        # Recorrência
        self.chk_recorrente = QCheckBox("Repetir toda semana")
        self.chk_recorrente.toggled.connect(self._toggle_recorrencia)

        # Dias da semana (visível só quando recorrente)
        self.widget_dias = QWidget()
        dias_layout = QHBoxLayout(self.widget_dias)
        dias_layout.setContentsMargins(0, 0, 0, 0)
        dias_layout.setSpacing(6)
        self._dia_cbs = []
        for nome in DIAS_NOMES:
            cb = QCheckBox(nome)
            self._dia_cbs.append(cb)
            dias_layout.addWidget(cb)
        dias_layout.addStretch()
        self.widget_dias.setEnabled(False)

        # Experimental
        self.chk_experimental = QCheckBox("Aula experimental")

        # Observação
        self.observacao = QTextEdit()
        self.observacao.setFixedHeight(60)
        self.observacao.setPlaceholderText("Observações sobre a aula...")

        form.addRow("Aluno *", self.combo_aluno)
        form.addRow("Data início *", self.data)
        form.addRow("Hora início *", self.hora_inicio)
        form.addRow("Hora fim", self.hora_fim)
        form.addRow("", self.chk_recorrente)
        form.addRow("Dias da semana", self.widget_dias)
        form.addRow("", self.chk_experimental)
        form.addRow("Observação", self.observacao)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Salvar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(self._salvar)
        buttons.rejected.connect(self.reject)

        layout.addLayout(form)
        layout.addSpacing(8)
        layout.addWidget(buttons)

        if aula_id is not None:
            self._preencher()

    def _carregar_alunos(self):
        self.combo_aluno.clear()
        self._alunos = database.get_all_alunos()
        for aluno in self._alunos:
            self.combo_aluno.addItem(aluno["nome"], userData=aluno["id"])

    def _toggle_recorrencia(self, checked):
        self.widget_dias.setEnabled(checked)
        if checked and not any(cb.isChecked() for cb in self._dia_cbs):
            # Pré-seleciona o dia da data escolhida (Qt: dayOfWeek 1=Seg, 7=Dom)
            dow = self.data.date().dayOfWeek() - 1
            self._dia_cbs[dow].setChecked(True)

    def _preencher(self):
        aula = database.get_aula(self.aula_id)
        if not aula:
            return

        idx = self.combo_aluno.findData(aula["aluno_id"])
        if idx >= 0:
            self.combo_aluno.setCurrentIndex(idx)

        partes = aula["data"].split("-")
        self.data.setDate(QDate(int(partes[0]), int(partes[1]), int(partes[2])))

        h, m = map(int, aula["hora_inicio"].split(":"))
        self.hora_inicio.setTime(QTime(h, m))

        if aula["hora_fim"]:
            h2, m2 = map(int, aula["hora_fim"].split(":"))
            self.hora_fim.setTime(QTime(h2, m2))

        if aula["recorrente"]:
            self.chk_recorrente.setChecked(True)
            dias_semana = aula["dias_semana"]
            if dias_semana:
                dias = [int(d) for d in dias_semana.split(",")]
                for i, cb in enumerate(self._dia_cbs):
                    cb.setChecked(i in dias)

        self.observacao.setPlainText(aula["observacao"] or "")
        if aula["experimental"]:
            self.chk_experimental.setChecked(True)

    def _salvar(self):
        if self.combo_aluno.count() == 0:
            QMessageBox.warning(self, "Sem alunos", "Cadastre um aluno antes de agendar aula.")
            return

        recorrente = 1 if self.chk_recorrente.isChecked() else 0

        if recorrente:
            dias_selecionados = [str(i) for i, cb in enumerate(self._dia_cbs) if cb.isChecked()]
            if not dias_selecionados:
                QMessageBox.warning(self, "Dias não selecionados",
                                    "Selecione ao menos um dia da semana para a aula recorrente.")
                return
            dias_semana = ",".join(dias_selecionados)
        else:
            dias_semana = None

        aluno_id = self.combo_aluno.currentData()
        data_str = self.data.date().toString("yyyy-MM-dd")
        hora_inicio = self.hora_inicio.time().toString("HH:mm")
        hora_fim = self.hora_fim.time().toString("HH:mm")

        dados = {
            "aluno_id": aluno_id,
            "data": data_str,
            "hora_inicio": hora_inicio,
            "hora_fim": hora_fim if hora_fim != "00:00" else None,
            "recorrente": recorrente,
            "recorrencia_fim": None,
            "dias_semana": dias_semana,
            "observacao": self.observacao.toPlainText().strip() or None,
            "experimental": 1 if self.chk_experimental.isChecked() else 0,
        }

        if self.aula_id is None:
            database.insert_aula(dados)
        else:
            database.update_aula(self.aula_id, dados)

        self.accept()
