import sys
from banco import conectar_banco

conexao = conectar_banco()
cursor = conexao.execute("UPDATE usuarios SET tipo = 'adm' WHERE login = ?", (sys.argv[1],))
conexao.commit()
conexao.close()

print(f"{cursor.rowcount} usuário(s) agora é(são) ADM")
