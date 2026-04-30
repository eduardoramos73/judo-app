from datetime import date
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QScrollArea,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import database
from ui import tema

MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
         "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]


class Card(QFrame):
    def __init__(self, titulo, valor, subtitulo="", cor="#89b4fa", parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        self.setObjectName("card_dashboard")
        modo = tema.modo_atual()
        bg = "#22223a" if modo == "dark" else "#ebebf5"
        border = "#313244" if modo == "dark" else "#ccccdd"
        self.setStyleSheet(f"""
            QFrame#card_dashboard {{
                background-color: {bg};
                border: 1px solid {border};
                border-left: 4px solid {cor};
                border-radius: 6px;
                min-width: 160px;
                min-height: 100px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(4)
        layout.setContentsMargins(16, 14, 16, 14)

        lbl_titulo = QLabel(titulo)
        lbl_titulo.setFont(QFont("Segoe UI", 10))
        lbl_titulo.setStyleSheet(f"color: {cor};")
        layout.addWidget(lbl_titulo)

        lbl_valor = QLabel(str(valor))
        lbl_valor.setFont(QFont("Segoe UI", 32, QFont.Bold))
        lbl_valor.setStyleSheet(f"color: {cor};")
        layout.addWidget(lbl_valor)

        if subtitulo:
            lbl_sub = QLabel(subtitulo)
            lbl_sub.setFont(QFont("Segoe UI", 9))
            lbl_sub.setStyleSheet("color: #9399b2;")
            lbl_sub.setWordWrap(True)
            layout.addWidget(lbl_sub)

        layout.addStretch()


class DashboardWidget(QWidget):
    def __init__(self):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 20, 20, 20)
        outer.setSpacing(12)

        cab = QHBoxLayout()
        titulo = QLabel("Dashboard")
        titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))
        cab.addWidget(titulo)
        cab.addStretch()
        btn_atualizar = QPushButton("Atualizar")
        btn_atualizar.setFixedWidth(90)
        btn_atualizar.clicked.connect(self._carregar)
        cab.addWidget(btn_atualizar)
        outer.addLayout(cab)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        container = QWidget()
        self._layout_conteudo = QVBoxLayout(container)
        self._layout_conteudo.setSpacing(20)
        self._layout_conteudo.setContentsMargins(0, 0, 0, 0)

        self._grid_cards = QGridLayout()
        self._grid_cards.setSpacing(14)
        self._layout_conteudo.addLayout(self._grid_cards)

        # Seção de detalhes
        self._frame_aniversariantes = self._criar_secao("Aniversariantes do Mês")
        self._layout_aniv = QVBoxLayout(self._frame_aniversariantes)
        self._layout_aniv.setSpacing(4)
        self._layout_conteudo.addWidget(self._frame_aniversariantes)

        self._frame_faltas = self._criar_secao("Alunos com Faltas Consecutivas (3+)")
        self._layout_faltas = QVBoxLayout(self._frame_faltas)
        self._layout_faltas.setSpacing(4)
        self._layout_conteudo.addWidget(self._frame_faltas)

        self._layout_conteudo.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

        self._carregar()

    def _criar_secao(self, titulo):
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        lbl = QLabel(titulo)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Bold))
        lbl.setParent(frame)
        # layout will be set by caller
        return frame

    def _limpar_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _carregar(self):
        hoje = date.today()
        mes = hoje.month
        ano = hoje.year

        # Aulas de hoje
        aulas_hoje = database.get_aulas_por_data(hoje.isoformat())
        n_aulas = len(aulas_hoje)

        # Pagamentos pendentes do mês
        resumo_pag = database.get_resumo_pagamentos(mes, ano)
        total_alunos = resumo_pag["total_alunos"] or 0
        pagos = resumo_pag["pagos"] or 0
        isentos = resumo_pag["isentos"] or 0
        pendentes = total_alunos - pagos - isentos

        # Aniversariantes do mês
        aniversariantes = database.get_aniversariantes_mes(mes, ano)
        n_aniv = len(aniversariantes)

        # Faltas consecutivas
        faltas_cons = database.get_faltas_consecutivas()
        n_faltas = len(faltas_cons)

        # Limpar e recriar cards
        self._limpar_layout(self._grid_cards)

        cards = [
            ("Aulas Hoje", n_aulas, hoje.strftime("%A, %d/%m").capitalize(), "#89b4fa"),
            ("Pagamentos Pendentes", pendentes, f"{MESES[mes-1]}/{ano}", "#f38ba8"),
            ("Aniversariantes", n_aniv, f"Em {MESES[mes-1]}", "#a6e3a1"),
            ("Faltas Consecutivas", n_faltas, "Alunos com 3+ faltas", "#fab387"),
        ]
        for i, (titulo, valor, sub, cor) in enumerate(cards):
            card = Card(titulo, valor, sub, cor)
            self._grid_cards.addWidget(card, 0, i)

        # Seção aniversariantes
        self._limpar_layout(self._layout_aniv)
        titulo_aniv = QLabel("Aniversariantes do Mês")
        titulo_aniv.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self._layout_aniv.addWidget(titulo_aniv)

        if aniversariantes:
            for al in aniversariantes:
                dia = al.get("dia", "")
                nome = al.get("nome", "")
                lbl = QLabel(f"  {dia:02d}/{mes:02d} — {nome}")
                lbl.setFont(QFont("Segoe UI", 10))
                self._layout_aniv.addWidget(lbl)
        else:
            self._layout_aniv.addWidget(QLabel("  Nenhum aniversariante este mês."))

        # Seção faltas consecutivas
        self._limpar_layout(self._layout_faltas)
        titulo_faltas = QLabel("Alunos com Faltas Consecutivas (3+)")
        titulo_faltas.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self._layout_faltas.addWidget(titulo_faltas)

        if faltas_cons:
            for item in faltas_cons:
                lbl = QLabel(f"  {item['aluno_nome']} — {item['consecutivas']} faltas seguidas")
                lbl.setFont(QFont("Segoe UI", 10))
                lbl.setStyleSheet("color: #f38ba8;")
                self._layout_faltas.addWidget(lbl)
        else:
            self._layout_faltas.addWidget(QLabel("  Nenhum aluno com 3+ faltas consecutivas."))
