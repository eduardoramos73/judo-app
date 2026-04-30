import sys
import os
from datetime import date
from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtGui import QFont, QIcon
import database
import backup
from ui import tema
from ui.main_window import MainWindow

if getattr(sys, 'frozen', False):
    _BASE_DIR = os.path.dirname(sys.executable)
else:
    _BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    database.init_db()
    backup.fazer_backup()

    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setStyle("Fusion")

    # Aplica tema salvo
    tema.aplicar(app, tema.carregar())

    icone_path = os.path.join(_BASE_DIR, "icon.png")
    if os.path.exists(icone_path):
        app.setWindowIcon(QIcon(icone_path))

    # Notificação de aulas do dia
    aulas_hoje = database.get_aulas_por_data(date.today().isoformat())
    if aulas_hoje:
        linhas = "\n".join(
            f"  {a['hora_inicio']}  —  {a['aluno_nome']}"
            for a in sorted(aulas_hoje, key=lambda x: x["hora_inicio"])
        )
        QMessageBox.information(
            None,
            "Aulas de Hoje",
            f"Você tem {len(aulas_hoje)} aula(s) hoje:\n\n{linhas}",
        )

    # Aniversariantes
    aniversariantes = database.get_aniversariantes_hoje()
    if aniversariantes:
        nomes = "\n".join(f"  • {a['nome']}" for a in aniversariantes)
        QMessageBox.information(
            None,
            "Aniversariantes de Hoje",
            f"Parabéns aos alunos que fazem aniversário hoje!\n\n{nomes}",
        )

    # Alerta de pagamentos vencidos
    vencidos = database.get_pagamentos_vencidos()
    if vencidos:
        _meses = ["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]
        linhas_v = "\n".join(
            f"  • {p['nome']}  ({_meses[p['mes']-1]}/{p['ano']})"
            for p in vencidos
        )
        QMessageBox.warning(
            None,
            "Pagamentos Vencidos",
            f"Atenção! Os seguintes pagamentos estão pendentes:\n\n{linhas_v}",
        )

    # Alerta de faltas consecutivas
    faltas = database.get_faltas_consecutivas(minimo=3)
    if faltas:
        linhas = "\n".join(
            f"  • {f['aluno_nome']}  ({f['consecutivas']} faltas seguidas)"
            for f in faltas
        )
        QMessageBox.warning(
            None,
            "Alerta de Faltas",
            f"Os seguintes alunos têm 3 ou mais faltas consecutivas:\n\n{linhas}",
        )

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
