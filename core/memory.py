import sqlite3
from pathlib import Path


# Caminho do banco de dados
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "nexus.db"


def inicializar_banco():

    DB_PATH.parent.mkdir(exist_ok=True)

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mensagens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            data_hora DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria TEXT NOT NULL,
            informacao TEXT NOT NULL,
            data_hora DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conexao.commit()
    conexao.close()
    
def salvar_mensagem(role, content):

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO mensagens (role, content)
        VALUES (?, ?)
    """, (role, content))

    conexao.commit()
    conexao.close()
    
    
def salvar_memoria(categoria, informacao):

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO memorias (categoria, informacao)
        VALUES (?, ?)
    """, (categoria, informacao))

    conexao.commit()
    conexao.close()

def carregar_historico():

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        SELECT role, content
        FROM mensagens
        ORDER BY id ASC
    """)

    mensagens = cursor.fetchall()

    conexao.close()

    historico = []

    for role, content in mensagens:
        historico.append({
            "role": role,
            "content": content
        })

    return historico   

def carregar_memorias():

    conexao = sqlite3.connect(DB_PATH)

    cursor = conexao.cursor()

    cursor.execute("""
        SELECT categoria, informacao
        FROM memorias
        ORDER BY id ASC
    """)

    memorias = cursor.fetchall()

    conexao.close()

    return memorias 