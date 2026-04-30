import csv
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QDateEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFileDialog,
)
from PyQt5.QtCore import QDate, Qt
from PyQt5.QtGui import QFont, QTextDocument
from PyQt5.QtPrintSupport import QPrinter
import database


class RelatorioWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        titulo = QLabel("Relatório de Frequência")
        titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(titulo)

        # Filtros
        filtros = QHBoxLayout()

        filtros.addWidget(QLabel("Aluno:"))
        self.combo_aluno = QComboBox()
        self.combo_aluno.setMinimumWidth(200)
        filtros.addWidget(self.combo_aluno)

        filtros.addSpacing(20)
        filtros.addWidget(QLabel("De:"))
        self.data_inicio = QDateEdit()
        self.data_inicio.setCalendarPopup(True)
        self.data_inicio.setDisplayFormat("dd/MM/yyyy")
        self.data_inicio.setDate(QDate.currentDate().addMonths(-1))
        filtros.addWidget(self.data_inicio)

        filtros.addWidget(QLabel("Até:"))
        self.data_fim = QDateEdit()
        self.data_fim.setCalendarPopup(True)
        self.data_fim.setDisplayFormat("dd/MM/yyyy")
        self.data_fim.setDate(QDate.currentDate())
        filtros.addWidget(self.data_fim)

        filtros.addSpacing(20)
        btn_gerar = QPushButton("Gerar Relatório")
        btn_gerar.clicked.connect(self._gerar)
        filtros.addWidget(btn_gerar)

        btn_csv = QPushButton("Exportar CSV")
        btn_csv.clicked.connect(self._exportar_csv)
        filtros.addWidget(btn_csv)

        btn_pdf = QPushButton("Exportar PDF")
        btn_pdf.clicked.connect(self._exportar_pdf)
        filtros.addWidget(btn_pdf)

        filtros.addStretch()
        layout.addLayout(filtros)

        # Tabela de resultados
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(6)
        self.tabela.setHorizontalHeaderLabels([
            "Aluno", "Total Registros", "Presentes", "Faltas", "Canceladas", "% Presença"
        ])
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.verticalHeader().setVisible(False)
        layout.addWidget(self.tabela)

        # Seção de Ranking
        from PyQt5.QtWidgets import QSpinBox
        ranking_ctrl = QHBoxLayout()
        lbl_ranking = QLabel("Ranking de Presença —")
        lbl_ranking.setFont(QFont("Segoe UI", 11, QFont.Bold))
        ranking_ctrl.addWidget(lbl_ranking)
        ranking_ctrl.addWidget(QLabel("Ano:"))
        self.spin_rank_ano = QSpinBox()
        self.spin_rank_ano.setRange(2020, 2040)
        from datetime import date as _date
        self.spin_rank_ano.setValue(_date.today().year)
        ranking_ctrl.addWidget(self.spin_rank_ano)
        btn_ranking = QPushButton("Gerar Ranking")
        btn_ranking.clicked.connect(self._gerar_ranking)
        ranking_ctrl.addWidget(btn_ranking)
        ranking_ctrl.addStretch()
        layout.addLayout(ranking_ctrl)

        self.tabela_ranking = QTableWidget()
        self.tabela_ranking.setColumnCount(5)
        self.tabela_ranking.setHorizontalHeaderLabels(
            ["Posição", "Aluno", "Presentes", "Total Aulas", "% Presença"])
        self.tabela_ranking.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabela_ranking.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela_ranking.setAlternatingRowColors(True)
        self.tabela_ranking.verticalHeader().setVisible(False)
        self.tabela_ranking.setMaximumHeight(250)
        layout.addWidget(self.tabela_ranking)

        self._carregar_alunos()

    def _carregar_alunos(self):
        self.combo_aluno.clear()
        self.combo_aluno.addItem("Todos os alunos", userData=None)
        for aluno in database.get_all_alunos():
            self.combo_aluno.addItem(aluno["nome"], userData=aluno["id"])

    def _gerar(self):
        aluno_id = self.combo_aluno.currentData()
        inicio = self.data_inicio.date().toString("yyyy-MM-dd")
        fim = self.data_fim.date().toString("yyyy-MM-dd")

        if inicio > fim:
            QMessageBox.warning(self, "Datas inválidas", "A data inicial deve ser anterior à data final.")
            return

        rows = database.get_relatorio(aluno_id, inicio, fim)
        self.tabela.setRowCount(0)

        for row in rows:
            r = self.tabela.rowCount()
            self.tabela.insertRow(r)

            presentes = row["presentes"] or 0
            faltas = row["faltas"] or 0
            total = presentes + faltas  # canceladas não entram no % de presença

            pct = f"{presentes / total * 100:.0f}%" if total > 0 else "—"

            self.tabela.setItem(r, 0, self._item(row["nome"]))
            self.tabela.setItem(r, 1, self._item(str(row["total"] or 0)))
            self.tabela.setItem(r, 2, self._item(str(presentes)))
            self.tabela.setItem(r, 3, self._item(str(faltas)))
            self.tabela.setItem(r, 4, self._item(str(row["canceladas"] or 0)))
            self.tabela.setItem(r, 5, self._item(pct))

    def _gerar_ranking(self):
        ano = self.spin_rank_ano.value()
        inicio = f"{ano}-01-01"
        fim = f"{ano}-12-31"
        rows = database.get_relatorio(None, inicio, fim)

        ranking = []
        for row in rows:
            presentes = row["presentes"] or 0
            faltas = row["faltas"] or 0
            total = presentes + faltas
            pct = presentes / total * 100 if total > 0 else 0
            ranking.append((row["nome"], presentes, total, pct))

        ranking.sort(key=lambda x: x[3], reverse=True)

        self.tabela_ranking.setRowCount(0)
        for pos, (nome, presentes, total, pct) in enumerate(ranking, 1):
            r = self.tabela_ranking.rowCount()
            self.tabela_ranking.insertRow(r)
            self.tabela_ranking.setItem(r, 0, self._item(f"{pos}º"))
            self.tabela_ranking.setItem(r, 1, self._item(nome))
            self.tabela_ranking.setItem(r, 2, self._item(str(presentes)))
            self.tabela_ranking.setItem(r, 3, self._item(str(total)))
            pct_txt = f"{pct:.0f}%"
            item_pct = self._item(pct_txt)
            if pct >= 75:
                from PyQt5.QtGui import QColor
                item_pct.setBackground(QColor("#a6e3a1"))
                item_pct.setForeground(QColor("#1e1e2e"))
            elif pct < 50:
                from PyQt5.QtGui import QColor
                item_pct.setBackground(QColor("#f38ba8"))
                item_pct.setForeground(QColor("#1e1e2e"))
            self.tabela_ranking.setItem(r, 4, item_pct)

    def _item(self, texto):
        item = QTableWidgetItem(texto)
        item.setTextAlignment(Qt.AlignCenter)
        return item

    def _exportar_csv(self):
        if self.tabela.rowCount() == 0:
            QMessageBox.information(self, "Vazio", "Gere o relatório antes de exportar.")
            return

        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar CSV", os.path.expanduser("~/relatorio_frequencia.csv"),
            "CSV (*.csv)"
        )
        if not caminho:
            return

        headers = ["Aluno", "Total Registros", "Presentes", "Faltas", "Canceladas", "% Presença"]
        with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for row in range(self.tabela.rowCount()):
                writer.writerow([
                    self.tabela.item(row, col).text()
                    for col in range(self.tabela.columnCount())
                ])

        QMessageBox.information(self, "Exportado", f"Arquivo salvo em:\n{caminho}")

    def _exportar_pdf(self):
        if self.tabela.rowCount() == 0:
            QMessageBox.information(self, "Vazio", "Gere o relatório antes de exportar.")
            return

        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar PDF", os.path.expanduser("~/relatorio_frequencia.pdf"),
            "PDF (*.pdf)"
        )
        if not caminho:
            return

        inicio = self.data_inicio.date().toString("dd/MM/yyyy")
        fim = self.data_fim.date().toString("dd/MM/yyyy")

        linhas_html = ""
        for row in range(self.tabela.rowCount()):
            cor = "#f5f5f5" if row % 2 == 0 else "#ffffff"
            linhas_html += f'<tr style="background:{cor};">'
            for col in range(self.tabela.columnCount()):
                linhas_html += f'<td align="center" style="padding:6px 10px;">{self.tabela.item(row, col).text()}</td>'
            linhas_html += "</tr>"

        html = f"""
        <html><body style="font-family: Arial, sans-serif; font-size: 12px;">
        <h2 style="color:#1e2a38;">Relatório de Frequência</h2>
        <p>Período: <b>{inicio}</b> a <b>{fim}</b></p>
        <table border="0" cellspacing="0" cellpadding="0" width="100%"
               style="border-collapse: collapse;">
          <thead>
            <tr style="background:#1e2a38; color:white;">
              <th style="padding:8px 10px; text-align:left;">Aluno</th>
              <th style="padding:8px 10px;">Total</th>
              <th style="padding:8px 10px;">Presentes</th>
              <th style="padding:8px 10px;">Faltas</th>
              <th style="padding:8px 10px;">Canceladas</th>
              <th style="padding:8px 10px;">% Presença</th>
            </tr>
          </thead>
          <tbody>{linhas_html}</tbody>
        </table>
        </body></html>
        """

        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(caminho)
        printer.setPageMargins(15, 15, 15, 15, QPrinter.Millimeter)

        doc = QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

        QMessageBox.information(self, "Exportado", f"PDF salvo em:\n{caminho}")
