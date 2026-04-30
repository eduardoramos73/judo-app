import sqlite3
import sys
import os
from datetime import date, timedelta

if getattr(sys, 'frozen', False):
    _BASE_DIR = os.path.dirname(sys.executable)
else:
    _BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(_BASE_DIR, "judo.db")
_conn = None


def get_conn():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(DB_PATH)
        _conn.row_factory = sqlite3.Row
        _conn.execute("PRAGMA foreign_keys = ON")
    return _conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS alunos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nome        TEXT NOT NULL,
            idade       INTEGER,
            responsavel TEXT,
            telefone    TEXT,
            diagnostico TEXT,
            observacoes TEXT,
            criado_em   TEXT DEFAULT (date('now'))
        );

        CREATE TABLE IF NOT EXISTS aulas (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id        INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
            data            TEXT NOT NULL,
            hora_inicio     TEXT NOT NULL,
            hora_fim        TEXT,
            recorrente      INTEGER DEFAULT 0,
            recorrencia_fim TEXT,
            observacao      TEXT
        );

        CREATE TABLE IF NOT EXISTS frequencia (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            aula_id  INTEGER NOT NULL REFERENCES aulas(id) ON DELETE CASCADE,
            data     TEXT NOT NULL,
            status   TEXT NOT NULL,
            UNIQUE(aula_id, data)
        );
    """)
    conn.commit()
    # Migração: adiciona foto_caminho se ainda não existir
    try:
        conn.execute("ALTER TABLE alunos ADD COLUMN foto_caminho TEXT")
        conn.commit()
    except Exception:
        pass
    # Migração: adiciona dias_semana para recorrência em múltiplos dias
    try:
        conn.execute("ALTER TABLE aulas ADD COLUMN dias_semana TEXT")
        conn.commit()
    except Exception:
        pass
    # Migração: adiciona observacao por sessão de frequência
    try:
        conn.execute("ALTER TABLE frequencia ADD COLUMN observacao TEXT")
        conn.commit()
    except Exception:
        pass
    # Migração: data de nascimento do aluno
    try:
        conn.execute("ALTER TABLE alunos ADD COLUMN data_nascimento TEXT")
        conn.commit()
    except Exception:
        pass
    # Migração: aula experimental
    try:
        conn.execute("ALTER TABLE aulas ADD COLUMN experimental INTEGER DEFAULT 0")
        conn.commit()
    except Exception:
        pass
    # Migração: tabela de anotações do aluno
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS anotacoes_aluno (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id  INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
            data      TEXT NOT NULL,
            texto     TEXT NOT NULL
        );
    """)
    conn.commit()
    # Migração: tabela de pagamentos
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS pagamentos (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id         INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
            mes              INTEGER NOT NULL,
            ano              INTEGER NOT NULL,
            valor            REAL,
            status           TEXT DEFAULT 'pendente',
            data_pagamento   TEXT,
            observacao       TEXT,
            UNIQUE(aluno_id, mes, ano)
        );
    """)
    conn.commit()
    # Migração: graduações
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS graduacoes (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id  INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
            nivel     TEXT NOT NULL,
            data      TEXT NOT NULL,
            observacao TEXT
        );
    """)
    conn.commit()
    # Migração: evolução técnica
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS evolucao_tecnica (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id  INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
            data      TEXT NOT NULL,
            texto     TEXT NOT NULL
        );
    """)
    conn.commit()
    # Migração: objetivos individuais
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS objetivos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id    INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
            descricao   TEXT NOT NULL,
            status      TEXT DEFAULT 'em andamento',
            criado_em   TEXT NOT NULL
        );
    """)
    conn.commit()


# ── Alunos ────────────────────────────────────────────────────────────────────

def get_all_alunos():
    return get_conn().execute(
        "SELECT * FROM alunos ORDER BY nome"
    ).fetchall()


def get_aluno(aluno_id):
    return get_conn().execute(
        "SELECT * FROM alunos WHERE id = ?", (aluno_id,)
    ).fetchone()


def insert_aluno(dados: dict):
    conn = get_conn()
    conn.execute(
        "INSERT INTO alunos (nome, idade, responsavel, telefone, diagnostico, observacoes, foto_caminho, data_nascimento) "
        "VALUES (:nome, :idade, :responsavel, :telefone, :diagnostico, :observacoes, :foto_caminho, :data_nascimento)",
        dados,
    )
    conn.commit()


def update_aluno(aluno_id: int, dados: dict):
    conn = get_conn()
    conn.execute(
        "UPDATE alunos SET nome=:nome, idade=:idade, responsavel=:responsavel, "
        "telefone=:telefone, diagnostico=:diagnostico, observacoes=:observacoes, "
        "foto_caminho=:foto_caminho, data_nascimento=:data_nascimento WHERE id=:id",
        {**dados, "id": aluno_id},
    )
    conn.commit()


def delete_aluno(aluno_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM alunos WHERE id = ?", (aluno_id,))
    conn.commit()


# ── Aulas ─────────────────────────────────────────────────────────────────────

def insert_aula(dados: dict):
    conn = get_conn()
    conn.execute(
        "INSERT INTO aulas (aluno_id, data, hora_inicio, hora_fim, recorrente, recorrencia_fim, dias_semana, observacao, experimental) "
        "VALUES (:aluno_id, :data, :hora_inicio, :hora_fim, :recorrente, :recorrencia_fim, :dias_semana, :observacao, :experimental)",
        dados,
    )
    conn.commit()


def update_aula(aula_id: int, dados: dict):
    conn = get_conn()
    conn.execute(
        "UPDATE aulas SET aluno_id=:aluno_id, data=:data, hora_inicio=:hora_inicio, "
        "hora_fim=:hora_fim, recorrente=:recorrente, recorrencia_fim=:recorrencia_fim, "
        "dias_semana=:dias_semana, observacao=:observacao, experimental=:experimental WHERE id=:id",
        {**dados, "id": aula_id},
    )
    conn.commit()


def delete_aula(aula_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM aulas WHERE id = ?", (aula_id,))
    conn.commit()


def get_aula(aula_id: int):
    return get_conn().execute(
        "SELECT a.*, al.nome as aluno_nome FROM aulas a "
        "JOIN alunos al ON al.id = a.aluno_id WHERE a.id = ?",
        (aula_id,)
    ).fetchone()


def get_aulas_por_data(data_str: str, aluno_id: int = None):
    """
    Retorna todas as aulas (avulsas e recorrentes) que ocorrem na data informada.
    Cada row inclui dados da aula + nome do aluno.
    Se aluno_id fornecido, filtra apenas as aulas daquele aluno.
    """
    conn = get_conn()
    target = date.fromisoformat(data_str)
    target_dow = target.weekday()  # 0=segunda, 6=domingo

    filtro_aluno = "AND a.aluno_id = ?" if aluno_id else ""
    params_aluno = (aluno_id,) if aluno_id else ()

    # Aulas avulsas nessa data
    avulsas = conn.execute(
        f"SELECT a.*, al.nome as aluno_nome FROM aulas a "
        f"JOIN alunos al ON al.id = a.aluno_id "
        f"WHERE a.recorrente = 0 AND a.data = ? {filtro_aluno}",
        (data_str,) + params_aluno
    ).fetchall()

    # Aulas recorrentes cujo dia da semana bate com a data e o intervalo cobre a data
    todas_recorrentes = conn.execute(
        f"SELECT a.*, al.nome as aluno_nome FROM aulas a "
        f"JOIN alunos al ON al.id = a.aluno_id "
        f"WHERE a.recorrente = 1 AND a.data <= ? {filtro_aluno}",
        (data_str,) + params_aluno
    ).fetchall()

    recorrentes = []
    for aula in todas_recorrentes:
        inicio = date.fromisoformat(aula["data"])
        dias_semana = aula["dias_semana"]
        if dias_semana:
            dias = [int(d) for d in dias_semana.split(",")]
        else:
            dias = [inicio.weekday()]
        if target_dow not in dias:
            continue
        fim_str = aula["recorrencia_fim"]
        if fim_str and date.fromisoformat(fim_str) < target:
            continue
        recorrentes.append(aula)

    return avulsas + recorrentes


def get_datas_com_aulas(ano: int, mes: int):
    """
    Retorna um set de strings YYYY-MM-DD com aulas no mês/ano informado.
    """
    conn = get_conn()
    primeiro = date(ano, mes, 1)
    # último dia do mês
    if mes == 12:
        ultimo = date(ano + 1, 1, 1) - timedelta(days=1)
    else:
        ultimo = date(ano, mes + 1, 1) - timedelta(days=1)

    primeiro_str = primeiro.isoformat()
    ultimo_str = ultimo.isoformat()

    # Avulsas no mês
    avulsas = conn.execute(
        "SELECT data FROM aulas WHERE recorrente = 0 AND data >= ? AND data <= ?",
        (primeiro_str, ultimo_str),
    ).fetchall()
    datas = {row["data"] for row in avulsas}

    # Recorrentes que podem ter ocorrências no mês
    recorrentes = conn.execute(
        "SELECT data, recorrencia_fim, dias_semana FROM aulas WHERE recorrente = 1 AND data <= ?",
        (ultimo_str,),
    ).fetchall()

    for row in recorrentes:
        inicio = date.fromisoformat(row["data"])
        fim = date.fromisoformat(row["recorrencia_fim"]) if row["recorrencia_fim"] else ultimo
        dias_semana = row["dias_semana"]
        if dias_semana:
            dias = [int(d) for d in dias_semana.split(",")]
        else:
            dias = [inicio.weekday()]
        atual = max(inicio, primeiro)
        while atual <= min(fim, ultimo):
            if atual.weekday() in dias:
                datas.add(atual.isoformat())
            atual += timedelta(days=1)

    return datas


def get_aulas_por_aluno(aluno_id: int):
    return get_conn().execute(
        "SELECT * FROM aulas WHERE aluno_id = ? ORDER BY data, hora_inicio",
        (aluno_id,)
    ).fetchall()


# ── Frequência ────────────────────────────────────────────────────────────────

def get_frequencia(aula_id: int, data_str: str):
    return get_conn().execute(
        "SELECT * FROM frequencia WHERE aula_id = ? AND data = ?",
        (aula_id, data_str)
    ).fetchone()


def upsert_frequencia(aula_id: int, data_str: str, status: str, observacao: str = None):
    conn = get_conn()
    conn.execute(
        "INSERT INTO frequencia (aula_id, data, status, observacao) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(aula_id, data) DO UPDATE SET status=excluded.status, observacao=excluded.observacao",
        (aula_id, data_str, status, observacao),
    )
    conn.commit()


def get_aniversariantes_hoje():
    """Retorna alunos cujo dia e mês de nascimento coincidem com hoje."""
    hoje = date.today()
    padrao = f"%-{hoje.month:02d}-{hoje.day:02d}"
    return get_conn().execute(
        "SELECT * FROM alunos WHERE data_nascimento LIKE ?",
        (padrao,)
    ).fetchall()


def get_faltas_consecutivas(minimo: int = 3):
    """Retorna alunos com pelo menos `minimo` faltas consecutivas (sem presença entre elas)."""
    conn = get_conn()
    alunos = conn.execute("SELECT id, nome FROM alunos ORDER BY nome").fetchall()
    resultado = []
    for aluno in alunos:
        registros = conn.execute(
            "SELECT f.status FROM frequencia f "
            "JOIN aulas a ON a.id = f.aula_id "
            "WHERE a.aluno_id = ? "
            "ORDER BY f.data DESC, a.hora_inicio DESC",
            (aluno["id"],)
        ).fetchall()
        consecutivas = 0
        for reg in registros:
            if reg["status"] == "falta":
                consecutivas += 1
            elif reg["status"] == "presente":
                break
        if consecutivas >= minimo:
            resultado.append({"aluno_nome": aluno["nome"], "consecutivas": consecutivas})
    return resultado


def get_frequencia_mensal(aluno_id: int, ano: int):
    """Retorna lista com total de presentes/faltas/canceladas por mês para o ano dado."""
    conn = get_conn()
    resultado = []
    for mes in range(1, 13):
        inicio = f"{ano}-{mes:02d}-01"
        if mes == 12:
            fim = f"{ano + 1}-01-01"
        else:
            fim = f"{ano}-{mes + 1:02d}-01"
        row = conn.execute(
            "SELECT "
            "SUM(CASE WHEN f.status='presente' THEN 1 ELSE 0 END) as presentes, "
            "SUM(CASE WHEN f.status='falta' THEN 1 ELSE 0 END) as faltas, "
            "SUM(CASE WHEN f.status='cancelada' THEN 1 ELSE 0 END) as canceladas "
            "FROM frequencia f JOIN aulas a ON a.id = f.aula_id "
            "WHERE a.aluno_id = ? AND f.data >= ? AND f.data < ?",
            (aluno_id, inicio, fim)
        ).fetchone()
        resultado.append({
            "mes": mes,
            "presentes": row["presentes"] or 0,
            "faltas": row["faltas"] or 0,
            "canceladas": row["canceladas"] or 0,
        })
    return resultado


def get_historico_aluno(aluno_id: int):
    """Retorna todas as sessões de frequência do aluno, ordenadas por data desc."""
    return get_conn().execute(
        "SELECT f.data, a.hora_inicio, a.hora_fim, f.status, f.observacao "
        "FROM frequencia f "
        "JOIN aulas a ON a.id = f.aula_id "
        "WHERE a.aluno_id = ? "
        "ORDER BY f.data DESC, a.hora_inicio DESC",
        (aluno_id,)
    ).fetchall()


# ── Anotações do Aluno ────────────────────────────────────────────────────────

def get_anotacoes_aluno(aluno_id: int):
    return get_conn().execute(
        "SELECT * FROM anotacoes_aluno WHERE aluno_id = ? ORDER BY data DESC, id DESC",
        (aluno_id,)
    ).fetchall()


def insert_anotacao(aluno_id: int, data_str: str, texto: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO anotacoes_aluno (aluno_id, data, texto) VALUES (?, ?, ?)",
        (aluno_id, data_str, texto)
    )
    conn.commit()


def update_anotacao(anotacao_id: int, texto: str):
    conn = get_conn()
    conn.execute("UPDATE anotacoes_aluno SET texto = ? WHERE id = ?", (texto, anotacao_id))
    conn.commit()


def delete_anotacao(anotacao_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM anotacoes_aluno WHERE id = ?", (anotacao_id,))
    conn.commit()


# ── Pagamentos ────────────────────────────────────────────────────────────────

def get_pagamentos_mes(mes: int, ano: int):
    """Retorna todos os alunos com status de pagamento no mês/ano (LEFT JOIN)."""
    return get_conn().execute(
        """
        SELECT al.id as aluno_id, al.nome,
               p.id as pagamento_id, p.valor, p.status,
               p.data_pagamento, p.observacao
        FROM alunos al
        LEFT JOIN pagamentos p ON p.aluno_id = al.id AND p.mes = ? AND p.ano = ?
        ORDER BY al.nome
        """,
        (mes, ano)
    ).fetchall()


def upsert_pagamento(aluno_id: int, mes: int, ano: int, dados: dict):
    conn = get_conn()
    conn.execute(
        """
        INSERT INTO pagamentos (aluno_id, mes, ano, valor, status, data_pagamento, observacao)
        VALUES (:aluno_id, :mes, :ano, :valor, :status, :data_pagamento, :observacao)
        ON CONFLICT(aluno_id, mes, ano) DO UPDATE SET
            valor=excluded.valor, status=excluded.status,
            data_pagamento=excluded.data_pagamento, observacao=excluded.observacao
        """,
        {**dados, "aluno_id": aluno_id, "mes": mes, "ano": ano},
    )
    conn.commit()


def get_resumo_pagamentos(mes: int, ano: int):
    row = get_conn().execute(
        """
        SELECT
            COUNT(DISTINCT al.id) as total_alunos,
            SUM(CASE WHEN p.status='pago' THEN 1 ELSE 0 END) as pagos,
            SUM(CASE WHEN p.status='isento' THEN 1 ELSE 0 END) as isentos,
            SUM(CASE WHEN p.valor IS NOT NULL AND p.status='pago' THEN p.valor ELSE 0 END) as total_valor
        FROM alunos al
        LEFT JOIN pagamentos p ON p.aluno_id = al.id AND p.mes = ? AND p.ano = ?
        """,
        (mes, ano)
    ).fetchone()
    return row


def get_historico_pagamentos(aluno_id: int):
    return get_conn().execute(
        "SELECT * FROM pagamentos WHERE aluno_id = ? ORDER BY ano DESC, mes DESC",
        (aluno_id,)
    ).fetchall()


def get_aniversariantes_mes(mes: int, ano: int):
    """Retorna lista de dicts {nome, dia} com aniversariantes do mês."""
    rows = get_conn().execute(
        "SELECT nome, data_nascimento FROM alunos WHERE data_nascimento IS NOT NULL"
    ).fetchall()
    resultado = []
    for row in rows:
        try:
            partes = row["data_nascimento"].split("-")
            if int(partes[1]) == mes:
                resultado.append({"nome": row["nome"], "dia": int(partes[2])})
        except Exception:
            pass
    resultado.sort(key=lambda x: x["dia"])
    return resultado


def get_frequencia_mensal_todos(ano: int):
    """Retorna dict {aluno_id: [12 dicts {mes, presentes, faltas, canceladas}]}"""
    conn = get_conn()
    alunos = conn.execute("SELECT id, nome FROM alunos ORDER BY nome").fetchall()
    resultado = {}
    for aluno in alunos:
        resultado[aluno["id"]] = get_frequencia_mensal(aluno["id"], ano)
    return resultado, [dict(a) for a in alunos]


def get_frequencia_mes_todos(mes: int, ano: int):
    """Retorna frequência de todos os alunos no mês/ano."""
    inicio = f"{ano}-{mes:02d}-01"
    if mes == 12:
        fim = f"{ano + 1}-01-01"
    else:
        fim = f"{ano}-{mes + 1:02d}-01"
    return get_conn().execute(
        """
        SELECT al.nome,
               SUM(CASE WHEN f.status='presente' THEN 1 ELSE 0 END) as presentes,
               SUM(CASE WHEN f.status='falta' THEN 1 ELSE 0 END) as faltas,
               SUM(CASE WHEN f.status='cancelada' THEN 1 ELSE 0 END) as canceladas,
               COUNT(f.id) as total
        FROM alunos al
        LEFT JOIN aulas a ON a.aluno_id = al.id
        LEFT JOIN frequencia f ON f.aula_id = a.id AND f.data >= ? AND f.data < ?
        GROUP BY al.id
        ORDER BY al.nome
        """,
        (inicio, fim)
    ).fetchall()


# ── Graduações ────────────────────────────────────────────────────────────────

def get_graduacoes(aluno_id: int):
    return get_conn().execute(
        "SELECT * FROM graduacoes WHERE aluno_id = ? ORDER BY data DESC",
        (aluno_id,)
    ).fetchall()


def insert_graduacao(aluno_id: int, dados: dict):
    conn = get_conn()
    conn.execute(
        "INSERT INTO graduacoes (aluno_id, nivel, data, observacao) VALUES (?, ?, ?, ?)",
        (aluno_id, dados["nivel"], dados["data"], dados.get("observacao"))
    )
    conn.commit()


def delete_graduacao(graduacao_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM graduacoes WHERE id = ?", (graduacao_id,))
    conn.commit()


# ── Evolução Técnica ──────────────────────────────────────────────────────────

def get_evolucao(aluno_id: int):
    return get_conn().execute(
        "SELECT * FROM evolucao_tecnica WHERE aluno_id = ? ORDER BY data DESC, id DESC",
        (aluno_id,)
    ).fetchall()


def insert_evolucao(aluno_id: int, data_str: str, texto: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO evolucao_tecnica (aluno_id, data, texto) VALUES (?, ?, ?)",
        (aluno_id, data_str, texto)
    )
    conn.commit()


def update_evolucao(evolucao_id: int, texto: str):
    conn = get_conn()
    conn.execute("UPDATE evolucao_tecnica SET texto = ? WHERE id = ?", (texto, evolucao_id))
    conn.commit()


def delete_evolucao(evolucao_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM evolucao_tecnica WHERE id = ?", (evolucao_id,))
    conn.commit()


# ── Objetivos ─────────────────────────────────────────────────────────────────

def get_objetivos(aluno_id: int):
    return get_conn().execute(
        "SELECT * FROM objetivos WHERE aluno_id = ? ORDER BY status, criado_em DESC",
        (aluno_id,)
    ).fetchall()


def insert_objetivo(aluno_id: int, descricao: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO objetivos (aluno_id, descricao, status, criado_em) VALUES (?, ?, 'em andamento', ?)",
        (aluno_id, descricao, date.today().isoformat())
    )
    conn.commit()


def update_objetivo_status(objetivo_id: int, status: str):
    conn = get_conn()
    conn.execute("UPDATE objetivos SET status = ? WHERE id = ?", (status, objetivo_id))
    conn.commit()


def delete_objetivo(objetivo_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM objetivos WHERE id = ?", (objetivo_id,))
    conn.commit()


def get_pagamentos_vencidos():
    """Retorna alunos com pagamento pendente/atrasado em meses anteriores ao atual."""
    hoje = date.today()
    return get_conn().execute(
        """
        SELECT al.nome, al.responsavel, p.mes, p.ano, p.status
        FROM pagamentos p
        JOIN alunos al ON al.id = p.aluno_id
        WHERE p.status IN ('pendente', 'atrasado')
          AND (p.ano < ? OR (p.ano = ? AND p.mes < ?))
        ORDER BY p.ano DESC, p.mes DESC, al.nome
        """,
        (hoje.year, hoje.year, hoje.month)
    ).fetchall()


def get_relatorio(aluno_id, data_inicio: str, data_fim: str):
    """
    Retorna lista de dicts com totais de frequência por aluno no período.
    Se aluno_id for None, retorna todos os alunos.
    """
    conn = get_conn()

    filtro_aluno = "AND a.aluno_id = :aluno_id" if aluno_id else ""
    rows = conn.execute(
        f"""
        SELECT
            al.id as aluno_id,
            al.nome,
            COUNT(f.id) as total,
            SUM(CASE WHEN f.status = 'presente' THEN 1 ELSE 0 END) as presentes,
            SUM(CASE WHEN f.status = 'falta' THEN 1 ELSE 0 END) as faltas,
            SUM(CASE WHEN f.status = 'cancelada' THEN 1 ELSE 0 END) as canceladas
        FROM alunos al
        LEFT JOIN aulas a ON a.aluno_id = al.id
        LEFT JOIN frequencia f ON f.aula_id = a.id AND f.data >= :inicio AND f.data <= :fim
        WHERE 1=1 {filtro_aluno}
        GROUP BY al.id
        ORDER BY al.nome
        """,
        {"aluno_id": aluno_id, "inicio": data_inicio, "fim": data_fim},
    ).fetchall()

    return rows
