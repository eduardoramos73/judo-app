"""
Popula o banco com dados de teste.
Execute: python popular_teste.py
"""
import sqlite3
import database
from datetime import date, timedelta

database.init_db()

# Limpa dados anteriores
conn = database.get_conn()
conn.execute("DELETE FROM frequencia")
conn.execute("DELETE FROM aulas")
conn.execute("DELETE FROM alunos")
conn.commit()
print("Banco limpo.")

alunos = [
    {"nome": "Lucas Ferreira",     "idade": 10, "responsavel": "Ana Ferreira",      "telefone": "11 99001-1111", "diagnostico": "Autismo leve (TEA)",           "observacoes": "Gosta de rotina.",               "foto_caminho": None, "data_nascimento": "2014-03-15"},
    {"nome": "Mariana Costa",      "idade": 12, "responsavel": "Carlos Costa",       "telefone": "11 99002-2222", "diagnostico": "Síndrome de Down",             "observacoes": "Muito sociável.",                "foto_caminho": None, "data_nascimento": "2012-07-22"},
    {"nome": "Pedro Alves",        "idade": 9,  "responsavel": "Juliana Alves",      "telefone": "11 99003-3333", "diagnostico": "TDAH",                         "observacoes": "Pausas curtas durante a aula.",  "foto_caminho": None, "data_nascimento": "2015-01-08"},
    {"nome": "Sofia Mendes",       "idade": 11, "responsavel": "Roberto Mendes",     "telefone": "11 99004-4444", "diagnostico": "Paralisia cerebral leve",      "observacoes": "Adaptações posturais.",          "foto_caminho": None, "data_nascimento": "2013-11-30"},
    {"nome": "Gabriel Santos",     "idade": 14, "responsavel": "Patrícia Santos",    "telefone": "11 99005-5555", "diagnostico": "Autismo moderado (TEA)",       "observacoes": "Evitar contato físico inesperado.", "foto_caminho": None, "data_nascimento": "2010-06-14"},
    {"nome": "Isabella Lima",      "idade": 8,  "responsavel": "Fernando Lima",      "telefone": "11 99006-6666", "diagnostico": "Síndrome de Down",             "observacoes": "Evolui rapidamente.",            "foto_caminho": None, "data_nascimento": "2016-09-05"},
    {"nome": "Matheus Rocha",      "idade": 13, "responsavel": "Camila Rocha",       "telefone": "11 99007-7777", "diagnostico": "Deficiência intelectual leve", "observacoes": "Boa coordenação motora.",        "foto_caminho": None, "data_nascimento": "2011-04-18"},
    {"nome": "Valentina Gomes",    "idade": 10, "responsavel": "Ricardo Gomes",      "telefone": "11 99008-8888", "diagnostico": "TDAH",                         "observacoes": "Responde bem a reforço positivo.", "foto_caminho": None, "data_nascimento": "2014-12-03"},
    {"nome": "Enzo Carvalho",      "idade": 11, "responsavel": "Denise Carvalho",    "telefone": "11 99009-9999", "diagnostico": "Autismo leve (TEA)",           "observacoes": "Prefere atividades individuais.", "foto_caminho": None, "data_nascimento": "2013-08-27"},
    {"nome": "Laura Pereira",      "idade": 9,  "responsavel": "Marcos Pereira",     "telefone": "11 99010-1010", "diagnostico": "Síndrome de Down",             "observacoes": "Ótima interação com colegas.",   "foto_caminho": None, "data_nascimento": "2015-02-11"},
    {"nome": "Arthur Oliveira",    "idade": 12, "responsavel": "Fernanda Oliveira",  "telefone": "11 99011-1111", "diagnostico": "Paralisia cerebral leve",      "observacoes": "Trabalhar equilíbrio.",          "foto_caminho": None, "data_nascimento": "2012-05-20"},
    {"nome": "Helena Ribeiro",     "idade": 15, "responsavel": "Paulo Ribeiro",      "telefone": "11 99012-1212", "diagnostico": "Deficiência intelectual leve", "observacoes": "Muito determinada.",            "foto_caminho": None, "data_nascimento": "2009-10-09"},
    {"nome": "Bernardo Souza",     "idade": 7,  "responsavel": "Aline Souza",        "telefone": "11 99013-1313", "diagnostico": "TDAH",                         "observacoes": "Alta energia, aulas dinâmicas.", "foto_caminho": None, "data_nascimento": "2017-03-25"},
    {"nome": "Manuela Teixeira",   "idade": 10, "responsavel": "Jorge Teixeira",     "telefone": "11 99014-1414", "diagnostico": "Autismo moderado (TEA)",       "observacoes": "Comunicação via figuras.",       "foto_caminho": None, "data_nascimento": "2014-07-07"},
    {"nome": "Davi Nascimento",    "idade": 13, "responsavel": "Simone Nascimento",  "telefone": "11 99015-1515", "diagnostico": "Síndrome de Down",             "observacoes": "Liderança natural no grupo.",    "foto_caminho": None, "data_nascimento": "2011-01-16"},
]

for a in alunos:
    database.insert_aluno(a)

todos = database.get_all_alunos()
mapa = {al["nome"]: al["id"] for al in todos}

hoje = date.today()
segunda = hoje - timedelta(days=hoje.weekday())

# Aulas de 15 min, distribuídas ao longo da semana
# Formato: (nome, dias_semana, hora_inicio, hora_fim, experimental)
agenda = [
    ("Lucas Ferreira",   "0,2",   "08:00", "08:15", 0),  # seg/qua
    ("Mariana Costa",    "0,2",   "08:15", "08:30", 0),  # seg/qua
    ("Pedro Alves",      "0,2",   "08:30", "08:45", 0),  # seg/qua
    ("Sofia Mendes",     "1,3",   "08:00", "08:15", 0),  # ter/qui
    ("Gabriel Santos",   "1,3",   "08:15", "08:30", 0),  # ter/qui
    ("Isabella Lima",    "1,3",   "08:30", "08:45", 0),  # ter/qui
    ("Matheus Rocha",    "0,2,4", "09:00", "09:15", 0),  # seg/qua/sex
    ("Valentina Gomes",  "0,2,4", "09:15", "09:30", 0),  # seg/qua/sex
    ("Enzo Carvalho",    "1,3",   "09:00", "09:15", 0),  # ter/qui
    ("Laura Pereira",    "1,3",   "09:15", "09:30", 0),  # ter/qui
    ("Arthur Oliveira",  "2,4",   "10:00", "10:15", 0),  # qua/sex
    ("Helena Ribeiro",   "2,4",   "10:15", "10:30", 0),  # qua/sex
    ("Bernardo Souza",   "3,5",   "10:00", "10:15", 1),  # qui/sáb — experimental
    ("Manuela Teixeira", "3,5",   "10:15", "10:30", 1),  # qui/sáb — experimental
    ("Davi Nascimento",  "4,6",   "11:00", "11:15", 0),  # sex/dom
]

# Mapeamento: dia da semana -> data da semana atual
dia_para_data = {i: (segunda + timedelta(days=i)).isoformat() for i in range(7)}

aulas_inseridas = 0
for nome, dias_str, hi, hf, exp in agenda:
    primeiro_dia = int(dias_str.split(",")[0])
    database.insert_aula({
        "aluno_id":       mapa[nome],
        "data":           dia_para_data[primeiro_dia],
        "hora_inicio":    hi,
        "hora_fim":       hf,
        "recorrente":     1,
        "recorrencia_fim": None,
        "dias_semana":    dias_str,
        "observacao":     None,
        "experimental":   exp,
    })
    aulas_inseridas += 1

print(f"Inseridos {len(alunos)} alunos e {aulas_inseridas} aulas recorrentes de 15 min.")
print("Abra o app para ver os dados.")
