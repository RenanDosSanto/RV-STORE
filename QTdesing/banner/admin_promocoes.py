import sys
import os
import time
import shutil
from PyQt6 import uic
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtWidgets import QLineEdit, QLabel, QPushButton, QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit, QCheckBox, QApplication, QFileDialog, QMessageBox

pasta_atual = os.path.dirname(os.path.abspath(__file__))
_QSS_PATH = os.path.join(os.path.dirname(pasta_atual), "rv_store_theme.qss")
try:
    with open(_QSS_PATH, encoding="utf-8") as _f:
        RV_STORE_QSS = _f.read()
except OSError:
    RV_STORE_QSS = ""
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(pasta_atual)), "banco"))
from banco import conectar_banco, formatar_data
pasta_imagens = os.path.join(os.path.dirname(pasta_atual), "imgs_promocoes")

ids_imagens = []
arquivos_imagens = []
ids_promocoes = []


def procurar_arquivo():
    caminho, arquivo = QFileDialog.getOpenFileName(
        janela,
        "Selecionar imagem",
        "",
        "Imagens (*.png *.jpg *.jpeg *.webp)")

    if caminho:
        campo_arquivo.setText(caminho)

        if not campo_nome.text().strip():
            campo_nome.setText(os.path.splitext(os.path.basename(caminho))[0])

        foto = QPixmap(caminho)
        preview.setPixmap(foto.scaled(preview.size(), Qt.AspectRatioMode.KeepAspectRatio))

def salvar_imagem():
    nome = campo_nome.text().strip()
    caminho = campo_arquivo.text().strip()

    if not nome or not caminho:
        QMessageBox.warning(
            janela,
            "Campos obrigatórios",
            "Informe o nome e escolha uma imagem!"
        )
        return

    os.makedirs(pasta_imagens, exist_ok=True)

    nome_arquivo = f"promo_{int(time.time())}_{os.path.basename(caminho)}"
    destino = os.path.join(pasta_imagens, nome_arquivo)

    shutil.copy2(caminho, destino)

    conexao = conectar_banco()
    cursor = conexao.cursor()

    sql = "INSERT INTO imagens (nome, arquivo) VALUES (?, ?)"
    cursor.execute(sql, (nome, nome_arquivo))
    conexao.commit()

    cursor.close()
    conexao.close()

    campo_nome.clear()
    campo_arquivo.clear()
    preview.clear()
    preview.setText("Pré-visualização")

    carregar_biblioteca()

    QMessageBox.information(
        janela,
        "Imagem salva",
        "Imagem salva na biblioteca!"
    )

def carregar_biblioteca():
    busca = "%" + campo_busca.text().strip() + "%"

    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("SELECT id, nome, arquivo FROM imagens WHERE nome LIKE ? ORDER BY id DESC", (busca,))
    imagens = cursor.fetchall()

    cursor.close()
    conexao.close()

    lista_imagens.clear()
    ids_imagens.clear()
    arquivos_imagens.clear()

    for id_imagem, nome, arquivo in imagens:
        icone = QIcon(os.path.join(pasta_imagens, arquivo))
        lista_imagens.addItem(QListWidgetItem(icone, nome))
        ids_imagens.append(id_imagem)
        arquivos_imagens.append(arquivo)

def excluir_imagem():
    linha = lista_imagens.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione uma imagem!")
        return

    id_imagem = ids_imagens[linha]

    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) FROM banners WHERE imagem_id = ?", (id_imagem,))
    em_uso = cursor.fetchone()[0]

    if em_uso > 0:
        cursor.close()
        conexao.close()
        QMessageBox.warning(
            janela,
            "Imagem em uso",
            "Essa imagem está no carrossel. Remova a promoção antes de excluir!"
        )
        return

    resposta = QMessageBox.question(janela, "Excluir", "Deseja excluir essa imagem?")

    if resposta == QMessageBox.StandardButton.Yes:
        cursor.execute("DELETE FROM imagens WHERE id = ?", (id_imagem,))
        conexao.commit()

        caminho = os.path.join(pasta_imagens, arquivos_imagens[linha])
        if os.path.exists(caminho):
            os.remove(caminho)

    cursor.close()
    conexao.close()

    carregar_biblioteca()

def adicionar_ao_carrossel():
    linha = lista_imagens.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione uma imagem na lista de imagens salvas!")
        return

    titulo = campo_titulo.text().strip()
    if not titulo:
        titulo = lista_imagens.item(linha).text()

    link = campo_link.text().strip()
    if not link:
        link = None

    inicio = campo_inicio.date().toString("yyyy-MM-dd")

    fim = None
    if campo_check_fim.isChecked():
        fim = campo_fim.date().toString("yyyy-MM-dd")

        if fim < inicio:
            QMessageBox.warning(janela, "Atenção", "A data final é antes da data inicial!")
            return

    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("SELECT COALESCE(MAX(ordem), 0) + 1 FROM banners")
    ordem = cursor.fetchone()[0]

    sql = """
        INSERT INTO banners
        (imagem_id, titulo, link, ordem, ativo, data_inicio, data_fim)
        VALUES (?, ?, ?, ?, 1, ?, ?)
    """

    cursor.execute(sql, (ids_imagens[linha], titulo, link, ordem, inicio, fim))
    conexao.commit()

    cursor.close()
    conexao.close()

    campo_titulo.clear()
    campo_link.clear()

    carregar_carrossel()

def carregar_carrossel(selecionar=-1):
    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("SELECT id, titulo, data_inicio, data_fim, ativo FROM banners ORDER BY ordem, id")
    promocoes = cursor.fetchall()

    cursor.close()
    conexao.close()

    tabela.setRowCount(len(promocoes))
    ids_promocoes.clear()

    for linha, promocao in enumerate(promocoes):
        id_promocao, titulo, inicio, fim, ativo = promocao

        ids_promocoes.append(id_promocao)

        texto_fim = "-"
        if fim:
            texto_fim = formatar_data(fim)

        texto_ativo = "Não"
        if ativo:
            texto_ativo = "Sim"

        valores = [str(linha + 1), titulo, formatar_data(inicio), texto_fim, texto_ativo]

        for coluna, valor in enumerate(valores):
            tabela.setItem(linha, coluna, QTableWidgetItem(valor))

    if selecionar >= 0:
        tabela.selectRow(selecionar)

def mover_promocao(passo):
    linha = tabela.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione uma promoção na tabela!")
        return

    destino = linha + passo

    if destino < 0 or destino >= len(ids_promocoes):
        return

    ids_promocoes[linha], ids_promocoes[destino] = ids_promocoes[destino], ids_promocoes[linha]

    conexao = conectar_banco()
    cursor = conexao.cursor()

    for posicao, id_promocao in enumerate(ids_promocoes, start=1):
        cursor.execute("UPDATE banners SET ordem = ? WHERE id = ?", (posicao, id_promocao))

    conexao.commit()

    cursor.close()
    conexao.close()

    carregar_carrossel(destino)

def alternar_ativa():
    linha = tabela.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione uma promoção na tabela!")
        return

    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute("UPDATE banners SET ativo = NOT ativo WHERE id = ?", (ids_promocoes[linha],))
    conexao.commit()

    cursor.close()
    conexao.close()

    carregar_carrossel(linha)

def remover_promocao():
    linha = tabela.currentRow()

    if linha < 0:
        QMessageBox.warning(janela, "Atenção", "Selecione uma promoção na tabela!")
        return

    resposta = QMessageBox.question(janela, "Remover", "Remover do carrossel? A imagem continua salva.")

    if resposta == QMessageBox.StandardButton.Yes:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        cursor.execute("DELETE FROM banners WHERE id = ?", (ids_promocoes[linha],))
        conexao.commit()

        cursor.close()
        conexao.close()

        carregar_carrossel()


app = QApplication(sys.argv)
janela = uic.loadUi(os.path.join(pasta_atual, "admin_promocoes.ui"))
if RV_STORE_QSS:
    janela.setStyleSheet(RV_STORE_QSS)

campo_nome = janela.findChild(QLineEdit, "lineEditNome")
campo_arquivo = janela.findChild(QLineEdit, "lineEditArquivo")
campo_busca = janela.findChild(QLineEdit, "lineEditBusca")
campo_titulo = janela.findChild(QLineEdit, "lineEditTituloPromo")
campo_link = janela.findChild(QLineEdit, "lineEditLink")
campo_inicio = janela.findChild(QDateEdit, "dateEditInicio")
campo_fim = janela.findChild(QDateEdit, "dateEditFim")
campo_check_fim = janela.findChild(QCheckBox, "checkBoxFim")
preview = janela.findChild(QLabel, "labelPreview")
lista_imagens = janela.findChild(QListWidget, "listBiblioteca")
tabela = janela.findChild(QTableWidget, "tableCarrossel")

campo_inicio.setDate(QDate.currentDate())
campo_fim.setDate(QDate.currentDate().addDays(30))
campo_fim.setEnabled(False)
tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

botao_procurar = janela.findChild(QPushButton, "btnProcurar")
botao_salvar = janela.findChild(QPushButton, "btnSalvarImagem")
botao_excluir = janela.findChild(QPushButton, "btnExcluirImagem")
botao_adicionar = janela.findChild(QPushButton, "btnAdicionar")
botao_subir = janela.findChild(QPushButton, "btnSubir")
botao_descer = janela.findChild(QPushButton, "btnDescer")
botao_alternar = janela.findChild(QPushButton, "btnAlternar")
botao_remover = janela.findChild(QPushButton, "btnRemover")

botao_procurar.clicked.connect(procurar_arquivo)
botao_salvar.clicked.connect(salvar_imagem)
botao_excluir.clicked.connect(excluir_imagem)
botao_adicionar.clicked.connect(adicionar_ao_carrossel)
botao_subir.clicked.connect(lambda: mover_promocao(-1))
botao_descer.clicked.connect(lambda: mover_promocao(1))
botao_alternar.clicked.connect(alternar_ativa)
botao_remover.clicked.connect(remover_promocao)

campo_busca.textChanged.connect(lambda: carregar_biblioteca())
campo_check_fim.toggled.connect(campo_fim.setEnabled)
lista_imagens.itemDoubleClicked.connect(lambda: adicionar_ao_carrossel())

carregar_biblioteca()
carregar_carrossel()

janela.show()
sys.exit(app.exec())
