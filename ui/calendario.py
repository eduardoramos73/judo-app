from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QCalendarWidget, QListWidget,
    QListWidgetItem, QLabel, QPushButton, QSplitter, QMessageBox, QComboBox,
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QTextCharFormat, QColor
import database
from ui.aula_form import AulaFormDialog
from ui.frequencia import FrequenciaDialog
from ui import tema

STATUS_COR = {
    "presente": "#a6e3a1",
    "falta": "#f38ba8",
    "cancelada": "#fab387",
}


class CalendarioWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Horizontal)

        # Lado esquerdo: calendário
        esq = QWidget()
        esq_layout = QVBoxLayout(esq)
        esq_layout.setContentsMargins(20, 20, 10, 20)

        titulo = QLabel("Calendário de Aulas")
        titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))
        esq_layout.addWidget(titulo)

        self.combo_aluno = QComboBox()
        self._carregar_alunos()
        self.combo_aluno.currentIndexChanged.connect(self._dia_selecionado)
        esq_layout.addWidget(self.combo_aluno)

        self.calendario = QCalendarWidget()
        self.calendario.setGridVisible(True)
        self.calendario.setMinimumWidth(420)
        self.calendario.selectionChanged.connect(self._dia_selecionado)
        self.calendario.currentPageChanged.connect(self._atualizar_highlights)
        esq_layout.addWidget(self.calendario)

        # Lado direito: painel de aulas do dia
        dir_ = QWidget()
        dir_layout = QVBoxLayout(dir_)
        dir_layout.setContentsMargins(10, 20, 20, 20)
        dir_layout.setSpacing(8)

        self.label_data = QLabel("Selecione um dia")
        self.label_data.setFont(QFont("Segoe UI", 12, QFont.Bold))

        self.lista_aulas = QListWidget()
        self.lista_aulas.itemDoubleClicked.connect(self._editar_aula)

        # Botões
        btn_agendar = QPushButton("+ Agendar Aula")
        btn_agendar.clicked.connect(self._nova_aula)

        self.btn_frequencia = QPushButton("Marcar Frequência")
        self.btn_frequencia.clicked.connect(self._marcar_frequencia)

        self.btn_editar = QPushButton("Editar Aula")
        self.btn_editar.clicked.connect(self._editar_aula)

        self.btn_excluir = QPushButton("Excluir Aula")
        self.btn_excluir.setStyleSheet("QPushButton { color: #e06c75; }")
        self.btn_excluir.clicked.connect(self._excluir_aula)

        dir_layout.addWidget(self.label_data)
        dir_layout.addWidget(self.lista_aulas)
        dir_layout.addWidget(btn_agendar)
        dir_layout.addWidget(self.btn_frequencia)
        dir_layout.addWidget(self.btn_editar)
        dir_layout.addWidget(self.btn_excluir)

        splitter.addWidget(esq)
        splitter.addWidget(dir_)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter)

        self._atualizar_highlights()
        self._dia_selecionado()

    def _carregar_alunos(self):
        self.combo_aluno.blockSignals(True)
        self.combo_aluno.clear()
        self.combo_aluno.addItem("Todos os alunos", userData=None)
        for aluno in database.get_all_alunos():
            self.combo_aluno.addItem(aluno["nome"], userData=aluno["id"])
        self.combo_aluno.blockSignals(False)

    def _data_atual_str(self):
        return self.calendario.selectedDate().toString("yyyy-MM-dd")

    def _dia_selecionado(self):
        qdate = self.calendario.selectedDate()
        data_str = qdate.toString("yyyy-MM-dd")
        dia, mes, ano = qdate.day(), qdate.month(), qdate.year()
        meses = ["jan", "fev", "mar", "abr", "mai", "jun",
                 "jul", "ago", "set", "out", "nov", "dez"]
        self.label_data.setText(f"Aulas em {dia:02d} de {meses[mes-1]} de {ano}")

        self.lista_aulas.clear()
        aluno_id = self.combo_aluno.currentData()
        aulas = database.get_aulas_por_data(data_str, aluno_id)

        for aula in sorted(aulas, key=lambda a: a["hora_inicio"]):
            freq = database.get_frequencia(aula["id"], data_str)
            status = freq["status"] if freq else None

            exp_txt = " [exp]" if aula["experimental"] else ""
            hora_fim_txt = f"–{aula['hora_fim']}" if aula["hora_fim"] else ""
            texto = f"{aula['hora_inicio']}{hora_fim_txt}  {aula['aluno_nome']}{exp_txt}"

            item = QListWidgetItem(texto)
            item.setData(Qt.UserRole, aula["id"])
            item.setData(Qt.UserRole + 1, aula["aluno_nome"])

            escuro = tema.modo_atual() == "dark"
            STATUS_COR_ESCURO = {
                "presente": "#2d6a4f",
                "falta":    "#7a1f2e",
                "cancelada":"#7a4a1e",
            }
            if status:
                cor = STATUS_COR_ESCURO[status] if escuro else STATUS_COR.get(status, "#ffffff")
                item.setBackground(QColor(cor))
                item.setForeground(QColor("#ffffff" if escuro else "#1e1e2e"))
                item.setToolTip(f"Frequência: {status}")
            elif aula["experimental"]:
                if escuro:
                    item.setBackground(QColor("#7c4daa"))
                    item.setForeground(QColor("#ffffff"))
                else:
                    item.setBackground(QColor("#cba6f7"))
                    item.setForeground(QColor("#1e1e2e"))
            else:
                item.setForeground(QColor("#ffffff" if escuro else "#1a1a2e"))

            self.lista_aulas.addItem(item)

    def _atualizar_highlights(self):
        ano = self.calendario.yearShown()
        mes = self.calendario.monthShown()
        datas = database.get_datas_com_aulas(ano, mes)
        aniversariantes = database.get_aniversariantes_mes(mes, ano)
        dias_aniversario = {a["dia"] for a in aniversariantes}

        modo = tema.modo_atual()
        escuro = (modo == "dark")

        # Formatos dependentes do tema
        fmt_header = QTextCharFormat()
        fmt_header.setFontWeight(QFont.Bold)
        if escuro:
            fmt_header.setBackground(QColor("#24243e"))
            fmt_header.setForeground(QColor("#89b4fa"))
        else:
            fmt_header.setBackground(QColor("#e0e0f0"))
            fmt_header.setForeground(QColor("#3355aa"))
        self.calendario.setHeaderTextFormat(fmt_header)

        fmt_fds = QTextCharFormat()
        if escuro:
            fmt_fds.setForeground(QColor("#cba6f7"))
        else:
            fmt_fds.setForeground(QColor("#cc4477"))
        self.calendario.setWeekdayTextFormat(Qt.Saturday, fmt_fds)
        self.calendario.setWeekdayTextFormat(Qt.Sunday, fmt_fds)

        # Limpa destaques individuais
        fmt_normal = QTextCharFormat()
        for dia in range(1, 32):
            try:
                self.calendario.setDateTextFormat(QDate(ano, mes, dia), fmt_normal)
            except Exception:
                pass

        fmt_aula = QTextCharFormat()
        if escuro:
            fmt_aula.setBackground(QColor("#2d2d52"))
            fmt_aula.setForeground(QColor("#89b4fa"))
        else:
            fmt_aula.setBackground(QColor("#d0ddf8"))
            fmt_aula.setForeground(QColor("#1a3a88"))
        fmt_aula.setFontWeight(QFont.Bold)

        fmt_aniv = QTextCharFormat()
        fmt_aniv.setBackground(QColor("#f9e2af"))
        fmt_aniv.setForeground(QColor("#1e1e2e"))
        fmt_aniv.setFontWeight(QFont.Bold)

        for data_str in datas:
            partes = data_str.split("-")
            qdate = QDate(int(partes[0]), int(partes[1]), int(partes[2]))
            self.calendario.setDateTextFormat(qdate, fmt_aula)

        for dia in dias_aniversario:
            try:
                qdate = QDate(ano, mes, dia)
                self.calendario.setDateTextFormat(qdate, fmt_aniv)
            except Exception:
                pass

    def _aula_id_selecionada(self):
        item = self.lista_aulas.currentItem()
        return item.data(Qt.UserRole) if item else None

    def _nova_aula(self):
        data_qdate = self.calendario.selectedDate()
        dlg = AulaFormDialog(self, data_inicial=data_qdate)
        if dlg.exec_() == AulaFormDialog.Accepted:
            self._dia_selecionado()
            self._atualizar_highlights()

    def _editar_aula(self):
        aula_id = self._aula_id_selecionada()
        if aula_id is None:
            QMessageBox.information(self, "Selecione", "Selecione uma aula para editar.")
            return
        dlg = AulaFormDialog(self, aula_id=aula_id)
        if dlg.exec_() == AulaFormDialog.Accepted:
            self._dia_selecionado()
            self._atualizar_highlights()

    def _excluir_aula(self):
        aula_id = self._aula_id_selecionada()
        if aula_id is None:
            QMessageBox.information(self, "Selecione", "Selecione uma aula para excluir.")
            return
        item = self.lista_aulas.currentItem()
        nome = item.data(Qt.UserRole + 1)
        resp = QMessageBox.question(
            self,
            "Confirmar exclusão",
            f'Excluir a aula de "{nome}"?\nOs registros de frequência desta aula serão removidos.',
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            database.delete_aula(aula_id)
            self._dia_selecionado()
            self._atualizar_highlights()

    def _marcar_frequencia(self):
        aula_id = self._aula_id_selecionada()
        if aula_id is None:
            QMessageBox.information(self, "Selecione", "Selecione uma aula para marcar frequência.")
            return
        item = self.lista_aulas.currentItem()
        aluno_nome = item.data(Qt.UserRole + 1)
        data_str = self._data_atual_str()

        dlg = FrequenciaDialog(self, aula_id=aula_id, data_str=data_str, aluno_nome=aluno_nome)
        if dlg.exec_() == FrequenciaDialog.Accepted:
            self._dia_selecionado()
