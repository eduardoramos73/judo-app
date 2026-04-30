"""
Gera icon.png para o JudoApp.
Execute: python gerar_icone.py
"""
import sys
import os

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter, QColor, QFont
from PyQt5.QtCore import Qt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def gerar():
    app = QApplication.instance() or QApplication(sys.argv)

    size = 64
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)

    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)

    # Fundo circular azul escuro
    p.setBrush(QColor("#1e3a5f"))
    p.setPen(Qt.NoPen)
    p.drawEllipse(2, 2, size - 4, size - 4)

    # Texto "JD"
    p.setPen(QColor("#ffffff"))
    fonte = QFont("Segoe UI", 22, QFont.Bold)
    p.setFont(fonte)
    p.drawText(pix.rect(), Qt.AlignCenter, "JD")

    p.end()

    png_path = os.path.join(BASE_DIR, "icon.png")
    pix.save(png_path, "PNG")
    print(f"PNG salvo em: {png_path}")

    # Converte para .ico usando Pillow
    try:
        from PIL import Image
        img = Image.open(png_path)
        ico_path = os.path.join(BASE_DIR, "icon.ico")
        img.save(ico_path, format="ICO", sizes=[(64, 64), (32, 32), (16, 16)])
        print(f"ICO salvo em: {ico_path}")
    except ImportError:
        print("Pillow não instalado — só o PNG foi gerado.")


if __name__ == "__main__":
    gerar()
