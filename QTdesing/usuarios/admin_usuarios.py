import sys
import os
from PyQt6 import uic
from PyQt6.QtWidgets import QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QApplication, QMessageBox

pasta_atual = os.path.dirname(os.path.abspath(__file__))
_QSS_PATH = os.path.join(os.path.dirname(pasta_atual), "rv_store_theme.qss")
try:
    with open(_QSS_PATH, encoding="utf-8") as _f:
        RV_STORE_QSS = _f.read()
except OSError:
    RV_STORE_QSS = ""
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(pasta_atual)), "banco"))
from banco import conectar_banco, formatar_data

ids_usuarios = []
tipos_usuarios = []


def contar_admins():
    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) FROM usuarios WHERE tipo = 'adm'")
    total = cursor.fetchone()[0]

    cursor.close()
    conexao.close()

    return total

def carregar_usuarios(selecionar=-1):
    busca = "%" + campo_busca.text().strip() + "%"

    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("SELECT id, nome, login, tipo, criado_em FROM usuarios WHERE nome LIKE ? OR login LIKE ? ORDER BY nome", (busca, busca))
    usuarios = cursor.fetchall()

    cursor.close()
    conexao.close()

    tabela.setRowCount(len(usuarios))
    ids_usuarios.clear()
    tipos_usuarios.clear()

    for linha, usuario in enumerate(usuarios):
        id_usuario, nome, login, tipo, criado_em = usuario

        ids_usuarios.append(id_usuario)
        tipos_usuarios.append(tipo)

        texto_tipo = "Cliente"
        if tipo == "adm":
            texto_tipo = "ADM"

        valores = [str(id_usuario), nome, login, texto_tipo, formatar_data(criado_em)]

        for coluna, valor in enumerate(valores):
            tabela.setItem(linha, coluna, QTableWidgetItem(valor))

    if selecionar >= 0:
        tabela.selectRow(selecionar)

def promover_adm():
    linha = tabela.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione um usuário na tabela!")
        return

    if tipos_usuarios[linha] == "adm":
        QMessageBox.warning(janela, "Atenção", "Esse usuário já é ADM!")
        return

    resposta = QMessageBox.question(janela, "Promover", "Promover esse usuário a ADM?")

    if resposta == QMessageBox.StandardButton.Yes:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        cursor.execute("UPDATE usuarios SET tipo = 'adm' WHERE id = ?", (ids_usuarios[linha],))
        conexao.commit()

        cursor.close()
        conexao.close()

        carregar_usuarios(linha)

def remover_adm():
    linha = tabela.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione um usuário na tabela!")
        return

    if tipos_usuarios[linha] != "adm":
        QMessageBox.warning(janela, "Atenção", "Esse usuário não é ADM!")
        return

    if contar_admins() <= 1:
        QMessageBox.warning(janela, "Atenção", "Esse é o único ADM. Promova outro usuário antes de remover!")
        return

    resposta = QMessageBox.question(janela, "Remover ADM", "Esse usuário volta a ser cliente. Continuar?")

    if resposta == QMessageBox.StandardButton.Yes:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        cursor.execute("UPDATE usuarios SET tipo = 'cliente' WHERE id = ?", (ids_usuarios[linha],))
        conexao.commit()

        cursor.close()
        conexao.close()

        carregar_usuarios(linha)

def excluir_usuario():
    linha = tabela.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione um usuário na tabela!")
        return

    if tipos_usuarios[linha] == "adm" and contar_admins() <= 1:
        QMessageBox.warning(janela, "Atenção", "Esse é o único ADM. Promova outro usuário antes de excluir!")
        return

    resposta = QMessageBox.question(janela, "Excluir", "Deseja excluir esse usuário? Essa ação não pode ser desfeita.")

    if resposta == QMessageBox.StandardButton.Yes:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        cursor.execute("DELETE FROM usuarios WHERE id = ?", (ids_usuarios[linha],))
        conexao.commit()

        cursor.close()
        conexao.close()

        carregar_usuarios()


app = QApplication(sys.argv)
janela = uic.loadUi(os.path.join(pasta_atual, "admin_usuarios.ui"))
if RV_STORE_QSS:
    janela.setStyleSheet(RV_STORE_QSS)

campo_busca = janela.findChild(QLineEdit, "lineEditBusca")
tabela = janela.findChild(QTableWidget, "tableUsuarios")

tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)

botao_promover = janela.findChild(QPushButton, "btnPromover")
botao_remover_adm = janela.findChild(QPushButton, "btnRemoverAdm")
botao_excluir = janela.findChild(QPushButton, "btnExcluir")

botao_promover.clicked.connect(promover_adm)
botao_remover_adm.clicked.connect(remover_adm)
botao_excluir.clicked.connect(excluir_usuario)

campo_busca.textChanged.connect(lambda: carregar_usuarios())

carregar_usuarios()

janela.show()
sys.exit(app.exec())
