import os
import sqlite3
from datetime import datetime
from decimal import Decimal

PASTA_BANCO = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_BANCO = os.path.join(PASTA_BANCO, "rv_store.db")
ARQUIVO_SCHEMA = os.path.join(PASTA_BANCO, "schema.sql")

sqlite3.register_adapter(Decimal, float)


def dicionario_por_linha(cursor, linha):
    return {coluna[0]: valor for coluna, valor in zip(cursor.description, linha)}


def conectar_banco():
    conexao = sqlite3.connect(ARQUIVO_BANCO, timeout=30)
    conexao.execute("PRAGMA foreign_keys = ON")
    with open(ARQUIVO_SCHEMA, encoding="utf-8") as arquivo:
        conexao.executescript(arquivo.read())
    return conexao


def formatar_data(texto):
    return datetime.strptime(str(texto)[:10], "%Y-%m-%d").strftime("%d/%m/%Y")
