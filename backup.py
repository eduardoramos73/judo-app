import shutil
import os
from datetime import datetime

_BASE = os.path.dirname(__file__)
DB_PATH = os.path.join(_BASE, "judo.db")
BACKUP_DIR = os.path.join(_BASE, "backups")
MAX_BACKUPS = 7


def fazer_backup():
    if not os.path.exists(DB_PATH):
        return
    os.makedirs(BACKUP_DIR, exist_ok=True)
    nome = f"judo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    shutil.copy2(DB_PATH, os.path.join(BACKUP_DIR, nome))
    # Remove backups mais antigos se passar do limite
    arquivos = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.endswith(".db")],
        reverse=True,
    )
    for antigo in arquivos[MAX_BACKUPS:]:
        os.remove(os.path.join(BACKUP_DIR, antigo))
