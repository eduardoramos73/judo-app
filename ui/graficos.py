from datetime import date
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSpinBox,
)
from PyQt5.QtGui import QFont
import database

try:
    import matplotlib
    matplotlib.use("Qt5Agg")
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
    from matplotlib.figure import Figure
    _HAS_MPL = True
except ImportError:
    _HAS_MPL = False

MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
         "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


class GraficosWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        titulo = QLabel("Gráficos de Frequência")
        titulo.setFont(QFont("Segoe UI", 14, QFont.Bold))
        layout.addWidget(titulo)

        if not _HAS_MPL:
            aviso = QLabel(
                "matplotlib não encontrado.\n"
                "Instale com:  pip install matplotlib\n"
                "Depois reinicie o aplicativo."
            )
            aviso.setStyleSheet("color: #f38ba8; font-size: 11px;")
            layout.addWidget(aviso)
            return

        # Controles
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Modo:"))
        self.combo_modo = QComboBox()
        self.combo_modo.addItem("Por Aluno", userData="aluno")
        self.combo_modo.addItem("Comparativo", userData="comparativo")
        ctrl.addWidget(self.combo_modo)
        ctrl.addSpacing(16)
        ctrl.addWidget(QLabel("Aluno:"))
        self.combo_aluno = QComboBox()
        self.combo_aluno.setMinimumWidth(220)
        ctrl.addWidget(self.combo_aluno)
        ctrl.addSpacing(20)
        ctrl.addWidget(QLabel("Ano:"))
        self.spin_ano = QSpinBox()
        self.spin_ano.setRange(2020, 2040)
        self.spin_ano.setValue(date.today().year)
        ctrl.addWidget(self.spin_ano)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        # Canvas matplotlib
        self.fig = Figure(figsize=(10, 5))
        self.fig.set_tight_layout(True)
        self.canvas = FigureCanvasQTAgg(self.fig)
        layout.addWidget(self.canvas)

        self._carregar_alunos()
        self.combo_modo.currentIndexChanged.connect(self._on_modo_changed)
        self.combo_aluno.currentIndexChanged.connect(self._atualizar)
        self.spin_ano.valueChanged.connect(self._atualizar)
        self._atualizar()

    def _on_modo_changed(self):
        modo = self.combo_modo.currentData()
        self.combo_aluno.setEnabled(modo == "aluno")
        self._atualizar()

    def _carregar_alunos(self):
        self.combo_aluno.blockSignals(True)
        self.combo_aluno.clear()
        self._alunos = database.get_all_alunos()
        for a in self._alunos:
            self.combo_aluno.addItem(a["nome"], userData=a["id"])
        self.combo_aluno.blockSignals(False)

    def _atualizar(self):
        if not _HAS_MPL or self.combo_aluno.count() == 0:
            return

        modo = self.combo_modo.currentData()
        ano = self.spin_ano.value()

        if modo == "comparativo":
            self._atualizar_comparativo(ano)
            return

        aluno_id = self.combo_aluno.currentData()
        dados = database.get_frequencia_mensal(aluno_id, ano)

        presentes = [d["presentes"] for d in dados]
        faltas = [d["faltas"] for d in dados]
        canceladas = [d["canceladas"] for d in dados]

        totais = [p + f + c for p, f, c in zip(presentes, faltas, canceladas)]
        pct = [
            round(p / t * 100, 1) if t > 0 else 0
            for p, t in zip(presentes, totais)
        ]

        self.fig.clear()
        ax1 = self.fig.add_subplot(111)

        x = list(range(1, 13))
        w = 0.6

        bot_f = presentes
        bot_c = [p + f for p, f in zip(presentes, faltas)]

        ax1.bar(x, presentes, w, label="Presentes", color="#a6e3a1", zorder=2)
        ax1.bar(x, faltas, w, bottom=bot_f, label="Faltas", color="#f38ba8", zorder=2)
        ax1.bar(x, canceladas, w, bottom=bot_c, label="Canceladas", color="#fab387", zorder=2)

        ax1.set_xticks(x)
        ax1.set_xticklabels(MESES)
        ax1.set_ylabel("Aulas")
        ax1.set_xlim(0.3, 12.7)
        ax1.legend(loc="upper left", fontsize=9)
        ax1.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)

        ax2 = ax1.twinx()
        ax2.plot(x, pct, "o-", color="#89b4fa", linewidth=2,
                 markersize=5, label="% Presença", zorder=3)
        ax2.set_ylabel("% Presença")
        ax2.set_ylim(0, 115)
        ax2.legend(loc="upper right", fontsize=9)

        # Estilo neutro (funciona em dark e light)
        self.fig.patch.set_facecolor("#ffffff")
        ax1.set_facecolor("#f8f8f8")
        for spine in list(ax1.spines.values()) + list(ax2.spines.values()):
            spine.set_edgecolor("#cccccc")
        for ax in (ax1, ax2):
            ax.tick_params(colors="#333333")
            ax.yaxis.label.set_color("#333333")
        ax1.xaxis.label.set_color("#333333")
        ax1.title.set_color("#333333")

        self.canvas.draw()

    def _atualizar_comparativo(self, ano):
        dados_todos = database.get_frequencia_mensal_todos(ano)
        alunos = database.get_all_alunos()

        self.fig.clear()
        ax = self.fig.add_subplot(111)

        cores = [
            "#89b4fa", "#a6e3a1", "#f38ba8", "#fab387", "#cba6f7",
            "#f9e2af", "#94e2d5", "#eba0ac", "#b4befe", "#a6adc8",
        ]

        x = list(range(1, 13))
        plotados = 0
        for i, aluno in enumerate(alunos):
            meses_dados = dados_todos.get(aluno["id"])
            if not meses_dados:
                continue
            pct = []
            for d in meses_dados:
                total = d["presentes"] + d["faltas"] + d["canceladas"]
                pct.append(round(d["presentes"] / total * 100, 1) if total > 0 else 0)
            cor = cores[plotados % len(cores)]
            ax.plot(x, pct, "o-", color=cor, linewidth=1.5,
                    markersize=4, label=aluno["nome"].split()[0], zorder=2)
            plotados += 1

        ax.set_xticks(x)
        ax.set_xticklabels(MESES)
        ax.set_ylabel("% Presença")
        ax.set_ylim(0, 115)
        ax.set_xlim(0.5, 12.5)
        ax.grid(linestyle="--", alpha=0.4, zorder=0)
        if plotados <= 15:
            ax.legend(fontsize=7, loc="upper right", ncol=2)

        self.fig.patch.set_facecolor("#ffffff")
        ax.set_facecolor("#f8f8f8")
        for spine in ax.spines.values():
            spine.set_edgecolor("#cccccc")
        ax.tick_params(colors="#333333")
        ax.yaxis.label.set_color("#333333")
        ax.set_title(f"% Presença por Aluno — {ano}", color="#333333")

        self.canvas.draw()
