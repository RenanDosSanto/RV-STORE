import mysql.connector
from datetime import date, datetime
from banco import conectar_banco

TABELAS = ["usuarios", "produtos", "imagens", "banners"]

origem = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="",
    database="rv_store"
)
destino = conectar_banco()
destino.execute("PRAGMA foreign_keys = OFF")

for tabela in TABELAS:
    cursor = origem.cursor(dictionary=True)
    cursor.execute(f"SELECT * FROM {tabela}")
    linhas = cursor.fetchall()
    cursor.close()

    for linha in linhas:
        colunas = ", ".join(linha.keys())
        marcadores = ", ".join("?" for _ in linha)
        valores = [str(v) if isinstance(v, (date, datetime)) else v for v in linha.values()]
        destino.execute(f"INSERT OR REPLACE INTO {tabela} ({colunas}) VALUES ({marcadores})", valores)

    print(f"{tabela}: {len(linhas)} registro(s) copiado(s)")

destino.commit()
destino.close()
origem.close()
