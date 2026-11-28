import sys
import os
import re
import shutil
from decimal import Decimal, InvalidOperation
from PyQt6 import uic
import sqlite3
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QLineEdit, QComboBox, QTextEdit, QApplication, QPushButton, QFileDialog,
    QMessageBox, QLabel, QCheckBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QHBoxLayout, QWidget
)

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
PASTA_SITE = os.path.dirname(os.path.dirname(PASTA_PROJETO))
sys.path.insert(0, os.path.join(PASTA_SITE, "banco"))
from banco import conectar_banco, dicionario_por_linha

ARQUIVO_UI_CADASTRO = os.path.join(PASTA_PROJETO, "cadastro_produto.ui")
ARQUIVO_UI_LISTA = os.path.join(PASTA_PROJETO, "lista_produtos.ui")
PASTA_IMAGENS_SITE = os.path.join(PASTA_SITE, "imgs_produtos")

CATEGORIAS_PRODUTO = ['Camiseta', 'Blusa', 'Calça', 'Calçados', 'Camisas', 'Regatas', 'Tops e Croppeds', 'Bodys', 'Moletons', 'Casacos e Jaquetas', 'Blazers', 'Suéteres e Tricôs', 'Shorts', 'Bermudas', 'Saias', 'Leggings', 'Calças Jeans', 'Calças de Alfaiataria', 'Calças Cargo', 'Calças Jogger', 'Vestidos', 'Macacões e Macaquinhos', 'Conjuntos', 'Macacões Jeans', 'Vestidos de Festa', 'Vestidos Casuais', 'Lingeries e Cuecas', 'Pijamas', 'Meias', 'Biquínis e Maiôs', 'Sungas e Saídas de Praia', 'Moda Fitness', 'Leggings Fitness', 'Tops Esportivos', 'Shorts Fitness', 'Roupas de Compressão', 'Tênis', 'Sandálias e Rasteirinhas', 'Botas e Coturnos', 'Sapatos Sociais e Scarpins', 'Chinelos e Slides', 'Mocassins e Sapatilhas', 'Tênis Casuais', 'Tênis Esportivos', 'Papetes', 'Alpargatas', 'Bolsas e Mochilas', 'Cintos', 'Bonés e Chapéus', 'Carteiras', 'Óculos e Relógios', 'Bijuterias e Semijoias', 'Colares', 'Pulseiras', 'Brincos', 'Anéis', 'Lenços e Echarpes', 'Necessaires', 'Moda Masculina', 'Moda Feminina', 'Moda Infantil', 'Moda Unissex', 'Moda Plus Size', 'Moda Casual', 'Moda Social', 'Moda Esportiva', 'Moda de Inverno', 'Moda de Verão', 'Roupas de Festa', 'Roupas de Trabalho', 'Moda Praia']
CALCADOS_CATEGORIAS = ['Alpargatas', 'Botas e Coturnos', 'Calcados', 'Calçados', 'Chinelos e Slides', 'Mocassins e Sapatilhas', 'Papetes', 'Sandálias e Rasteirinhas', 'Sapatos Sociais e Scarpins', 'Tenis', 'Tênis', 'Tênis Casuais', 'Tênis Esportivos']

# Estilo visual compartilhado (somente aparência)
_QSS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rv_store_theme.qss")
try:
    with open(_QSS_PATH, encoding="utf-8") as _f:
        RV_STORE_QSS = _f.read()
except OSError:
    RV_STORE_QSS = ""


def cadastrar_produto(nome, preco, desconto, categoria, estoque, descricao, tamanhos, imagens):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    sql = """
        INSERT INTO produtos
        (nome, preco, desconto, categoria, estoque, descricao, tamanhos,
        imagem1, imagem2, imagem3, imagem4, imagem5)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    valores = (
        nome, preco, desconto, categoria, estoque, descricao, tamanhos,
        imagens[0], imagens[1], imagens[2], imagens[3], imagens[4]
    )
    cursor.execute(sql, valores)
    conexao.commit()
    cursor.close()
    conexao.close()


def atualizar_produto(produto_id, nome, preco, desconto, categoria, estoque, descricao, tamanhos, imagens):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    sql = """
        UPDATE produtos SET
            nome = ?, preco = ?, desconto = ?, categoria = ?,
            estoque = ?, descricao = ?, tamanhos = ?,
            imagem1 = ?, imagem2 = ?, imagem3 = ?, imagem4 = ?, imagem5 = ?
        WHERE id = ?
    """
    valores = (
        nome, preco, desconto, categoria, estoque, descricao, tamanhos,
        imagens[0], imagens[1], imagens[2], imagens[3], imagens[4],
        produto_id
    )
    cursor.execute(sql, valores)
    # Remove do carrinho tamanhos que deixaram de estar disponíveis
    permitidos = {t.strip() for t in (tamanhos or "").split(",") if t.strip()}
    cursor.execute("SELECT id, tamanho FROM carrinho WHERE produto_id = ?", (produto_id,))
    for item_id, tam in cursor.fetchall():
        tam_norm = (tam or "").strip()
        if permitidos and tam_norm and tam_norm not in permitidos:
            cursor.execute("DELETE FROM carrinho WHERE id = ?", (item_id,))
        elif not permitidos and tam_norm:
            cursor.execute("DELETE FROM carrinho WHERE id = ?", (item_id,))
    conexao.commit()
    cursor.close()
    conexao.close()


def excluir_produto(produto_id):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
    conexao.commit()
    cursor.close()
    conexao.close()


def buscar_produtos(termo=""):
    conexao = conectar_banco()
    conexao.row_factory = dicionario_por_linha
    cursor = conexao.cursor()
    cursor.execute(
        "SELECT id, nome, categoria, preco, desconto, estoque "
        "FROM produtos WHERE nome LIKE ? ORDER BY nome",
        (f"%{termo}%",)
    )
    produtos = cursor.fetchall()
    cursor.close()
    conexao.close()
    return produtos


def buscar_produto_por_id(produto_id):
    conexao = conectar_banco()
    conexao.row_factory = dicionario_por_linha
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,))
    produto = cursor.fetchone()
    cursor.close()
    conexao.close()
    return produto


def converter_valor(texto):
    texto = texto.replace("R$", "").strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return Decimal(texto)


def normalizar_numeracao(texto):
    partes = [p for p in re.split(r"[,;\s]+", texto.strip()) if p]
    numeros = set()
    for parte in partes:
        if not parte.isdigit() or not 1 <= int(parte) <= 60:
            raise ValueError(parte)
        numeros.add(int(parte))
    resultado = ",".join(str(n) for n in sorted(numeros))
    if len(resultado) > 50:
        raise ValueError("muitos números")
    return resultado or None


def eh_calcado():
    return campo_categoria.currentText().strip() in CALCADOS_CATEGORIAS


def atualizar_campos_tamanho(*_):
    calcado = eh_calcado()
    campo_numeracao.setVisible(calcado)
    for checkbox in checkboxes_tamanho.values():
        if checkbox is not None:
            checkbox.setVisible(not calcado)
    if painel_numeracao is not None:
        painel_numeracao.setVisible(calcado)
    rotulo_tamanhos.setText("Numeração" if calcado else "Tamanhos")
    if calcado:
        sincronizar_checks_numeracao_do_campo()


def sincronizar_checks_numeracao_do_campo():
    if not checks_numeracao:
        return
    ativos = {
        p.strip() for p in re.split(r"[,;\s]+", campo_numeracao.text().strip()) if p.strip()
    }
    for num, chk in checks_numeracao.items():
        chk.blockSignals(True)
        chk.setChecked(str(num) in ativos)
        chk.blockSignals(False)


def ao_alternar_numeracao(_estado=None):
    if not checks_numeracao:
        return
    selecionados = [str(n) for n in sorted(checks_numeracao) if checks_numeracao[n].isChecked()]
    campo_numeracao.blockSignals(True)
    campo_numeracao.setText(",".join(selecionados))
    campo_numeracao.blockSignals(False)


def montar_painel_numeracao():
    """Checkboxes 34–44 para marcar/desmarcar numerações em edição e cadastro."""
    global painel_numeracao, checks_numeracao
    checks_numeracao = {}
    painel_numeracao = QWidget(janela)
    layout = QHBoxLayout(painel_numeracao)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)
    for n in range(34, 45):
        chk = QCheckBox(str(n), painel_numeracao)
        chk.toggled.connect(ao_alternar_numeracao)
        checks_numeracao[n] = chk
        layout.addWidget(chk)
    layout.addStretch(1)
    geo = campo_numeracao.geometry()
    painel_numeracao.setGeometry(geo.x(), geo.y() + geo.height() + 6, max(geo.width(), 420), 28)
    painel_numeracao.setVisible(False)
    campo_numeracao.textChanged.connect(lambda _t: sincronizar_checks_numeracao_do_campo())


def formatar_moeda(valor):
    if valor is None:
        return "—"
    return "R$ " + f"{valor:.2f}".replace(".", ",")


def resolver_caminho_imagem(caminho):
    if not caminho:
        return None
    if os.path.isabs(caminho) and os.path.exists(caminho):
        return caminho
    candidato = os.path.join(PASTA_SITE, caminho.replace("/", os.sep))
    if os.path.exists(candidato):
        return candidato
    candidato = os.path.join(PASTA_PROJETO, "imagens", os.path.basename(caminho))
    if os.path.exists(candidato):
        return candidato
    return None


def mostrar_imagem(numero, arquivo):
    imagem = janela.findChild(QLabel, f"lblImagem{numero}")
    if not imagem:
        return
    if arquivo:
        foto = QPixmap(arquivo)
        imagem.setPixmap(foto.scaled(
            imagem.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
    else:
        imagem.clear()
        imagem.setText(f"imagem -{numero}")


def salvar_produto():
    nome = campo_nome.text().strip()
    preco_texto = campo_preco.text().strip()
    desconto_texto = campo_desconto.text().strip()
    categoria = campo_categoria.currentText().strip()
    estoque_texto = campo_estoque.text().strip()
    descricao = campo_descricao.toPlainText().strip()
    if eh_calcado():
        texto_num = campo_numeracao.text().strip()
        if not texto_num:
            tamanhos = None
        else:
            try:
                tamanhos = normalizar_numeracao(texto_num)
            except ValueError:
                QMessageBox.warning(
                    janela,
                    "Numeração inválida",
                    "Informe a numeração só com números separados por vírgula (ex: 38,39,40), "
                    "entre 1 e 60, com no máximo 50 caracteres no total. "
                    "Para desmarcar numerações, remova-as da lista e salve."
                )
                return
    else:
        tamanhos = ",".join(
            tamanho for tamanho, checkbox in checkboxes_tamanho.items()
            if checkbox is not None and checkbox.isChecked()
        ) or None

    if not nome or not preco_texto or not categoria or not estoque_texto or not descricao:
        QMessageBox.warning(
            janela,
            "Campos obrigatórios",
            "Preencha todos os campos obrigatórios antes de salvar!"
        )
        return

    if not caminhos_imagens[0]:
        QMessageBox.warning(janela, "Imagem", "Adicione pelo menos a imagem 1 do produto!")
        return

    try:
        preco = converter_valor(preco_texto)
        estoque = int(estoque_texto)
    except (InvalidOperation, ValueError):
        QMessageBox.warning(janela, "Valor inválido", "Confira os campos Preço e Estoque.")
        return

    desconto = None
    if desconto_texto:
        try:
            desconto = converter_valor(desconto_texto)
        except InvalidOperation:
            QMessageBox.warning(janela, "Valor inválido", "Confira o campo Desconto.")
            return
        if desconto <= 0 or desconto >= preco:
            QMessageBox.warning(
                janela,
                "Desconto inválido",
                "O novo valor do desconto deve ser maior que zero e menor que o preço do produto."
            )
            return

    try:
        if produto_editando_id is None:
            cadastrar_produto(nome, preco, desconto, categoria, estoque,
                              descricao, tamanhos, caminhos_imagens)
            mensagem = "Produto cadastrado com sucesso!"
        else:
            atualizar_produto(produto_editando_id, nome, preco, desconto, categoria,
                              estoque, descricao, tamanhos, caminhos_imagens)
            mensagem = "Produto atualizado com sucesso!"
    except sqlite3.Error as erro:
        QMessageBox.critical(janela, "Erro no banco de dados", str(erro))
        return

    QMessageBox.information(janela, "Concluído", mensagem)
    limpar_tela()

    if janela_lista is not None and janela_lista.isVisible():
        carregar_tabela(campo_busca.text().strip())


def limpar_tela():
    global produto_editando_id
    produto_editando_id = None

    campo_nome.clear()
    campo_preco.clear()
    campo_desconto.clear()
    campo_estoque.clear()
    campo_categoria.setCurrentIndex(0)
    campo_descricao.clear()

    campo_numeracao.clear()
    for checkbox in checkboxes_tamanho.values():
        if checkbox is not None:
            checkbox.setChecked(False)
    atualizar_campos_tamanho()

    for numero in range(1, 6):
        mostrar_imagem(numero, None)

    for i in range(5):
        caminhos_imagens[i] = None

    botao_cadastrar.setText("Cadastrar")
    botao_cancelar.hide()
    botao_excluir.hide()
    janela.setWindowTitle("Cadastro de Produtos")


def carregar_produto_para_edicao(produto_id):
    global produto_editando_id

    try:
        produto = buscar_produto_por_id(produto_id)
    except sqlite3.Error as erro:
        QMessageBox.critical(janela, "Erro no banco de dados", str(erro))
        return

    if produto is None:
        QMessageBox.warning(janela, "Produto", "Produto não encontrado (talvez tenha sido removido).")
        return

    limpar_tela()
    produto_editando_id = produto["id"]

    campo_nome.setText(produto["nome"] or "")
    campo_preco.setText(f'{produto["preco"]:.2f}'.replace(".", ","))
    if produto.get("desconto") is not None:
        campo_desconto.setText(f'{produto["desconto"]:.2f}'.replace(".", ","))
    campo_estoque.setText(str(produto["estoque"]))
    campo_descricao.setPlainText(produto["descricao"] or "")

    indice = campo_categoria.findText(produto["categoria"] or "")
    if indice >= 0:
        campo_categoria.setCurrentIndex(indice)

    if eh_calcado():
        campo_numeracao.setText(produto["tamanhos"] or "")
        sincronizar_checks_numeracao_do_campo()
    else:
        tamanhos_salvos = {
            t.strip() for t in (produto["tamanhos"] or "").split(",") if t.strip()
        }
        for tamanho, checkbox in checkboxes_tamanho.items():
            if checkbox is not None:
                checkbox.setChecked(tamanho in tamanhos_salvos)

    for numero in range(1, 6):
        caminho_banco = produto[f"imagem{numero}"]
        caminhos_imagens[numero - 1] = caminho_banco
        mostrar_imagem(numero, resolver_caminho_imagem(caminho_banco))

    botao_cadastrar.setText("Salvar alterações")
    botao_cancelar.show()
    botao_excluir.show()
    janela.setWindowTitle(f'Editando produto #{produto["id"]}')
    janela.raise_()
    janela.activateWindow()


def excluir_produto_atual():
    if produto_editando_id is None:
        return

    caixa = QMessageBox(janela)
    caixa.setIcon(QMessageBox.Icon.Warning)
    caixa.setWindowTitle("Excluir produto")
    caixa.setText(f'Deseja realmente excluir "{campo_nome.text().strip()}"?')
    caixa.setInformativeText("Essa ação não pode ser desfeita.")
    botao_confirmar = caixa.addButton("Excluir", QMessageBox.ButtonRole.DestructiveRole)
    caixa.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
    caixa.exec()
    if caixa.clickedButton() is not botao_confirmar:
        return

    try:
        excluir_produto(produto_editando_id)
    except sqlite3.Error as erro:
        QMessageBox.critical(janela, "Erro no banco de dados", str(erro))
        return

    QMessageBox.information(janela, "Concluído", "Produto excluído com sucesso!")
    limpar_tela()

    if janela_lista is not None and janela_lista.isVisible():
        carregar_tabela(campo_busca.text().strip())


def selecionar_imagem(numero):
    caminho, arquivo = QFileDialog.getOpenFileName(
        janela,
        "Selecionar imagem",
        "",
        "Imagens (*.png *.jpg *.jpeg *.webp)")
    if caminho:
        os.makedirs(PASTA_IMAGENS_SITE, exist_ok=True)
        nome_arquivo = f"produto_{numero}_{os.path.basename(caminho)}"
        destino = os.path.join(PASTA_IMAGENS_SITE, nome_arquivo)
        shutil.copy2(caminho, destino)
        caminhos_imagens[numero - 1] = f"imgs_produtos/{nome_arquivo}"
        mostrar_imagem(numero, caminho)


def carregar_tabela(termo=""):
    try:
        produtos = buscar_produtos(termo.strip())
    except sqlite3.Error as erro:
        QMessageBox.critical(janela_lista, "Erro no banco de dados", str(erro))
        return

    tabela.setRowCount(len(produtos))
    for linha, produto in enumerate(produtos):
        valores = [
            str(produto["id"]),
            produto["nome"],
            produto["categoria"] or "",
            formatar_moeda(produto["preco"]),
            formatar_moeda(produto["desconto"]),
            str(produto["estoque"]),
        ]
        for coluna, valor in enumerate(valores):
            item = QTableWidgetItem(valor)
            if coluna == 0:
                item.setData(Qt.ItemDataRole.UserRole, produto["id"])
            tabela.setItem(linha, coluna, item)


def escolher_produto(linha, coluna):
    item_id = tabela.item(linha, 0)
    if item_id is None:
        return
    produto_id = item_id.data(Qt.ItemDataRole.UserRole)
    janela_lista.close()
    carregar_produto_para_edicao(produto_id)


def abrir_lista_produtos():
    global janela_lista, tabela, campo_busca

    if janela_lista is None:
        janela_lista = uic.loadUi(ARQUIVO_UI_LISTA)
        if RV_STORE_QSS:
            janela_lista.setStyleSheet(RV_STORE_QSS)
        campo_busca = janela_lista.findChild(QLineEdit, "txtBusca")
        tabela = janela_lista.findChild(QTableWidget, "tblProdutos")

        tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tabela.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tabela.setAlternatingRowColors(True)
        tabela.verticalHeader().setVisible(False)
        cabecalho = tabela.horizontalHeader()
        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        cabecalho.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        campo_busca.textChanged.connect(carregar_tabela)
        tabela.cellClicked.connect(escolher_produto)

    campo_busca.clear()
    carregar_tabela("")
    janela_lista.show()
    janela_lista.raise_()
    janela_lista.activateWindow()
    campo_busca.setFocus()


app = QApplication(sys.argv)
janela = uic.loadUi(ARQUIVO_UI_CADASTRO)
if RV_STORE_QSS:
    janela.setStyleSheet(RV_STORE_QSS)

caminhos_imagens = [None, None, None, None, None]
produto_editando_id = None
janela_lista = None
tabela = None
campo_busca = None

campo_nome = janela.findChild(QLineEdit, "txtNome")
campo_preco = janela.findChild(QLineEdit, "txtPreco")
campo_desconto = janela.findChild(QLineEdit, "txtDesconto")
campo_categoria = janela.findChild(QComboBox, "cmbCategoria")
if campo_categoria is not None:
    atual = campo_categoria.currentText()
    campo_categoria.clear()
    campo_categoria.addItems(CATEGORIAS_PRODUTO)
    idx = campo_categoria.findText(atual)
    campo_categoria.setCurrentIndex(idx if idx >= 0 else 0)
campo_estoque = janela.findChild(QLineEdit, "txtEstoque")
campo_descricao = janela.findChild(QTextEdit, "txtDescricao")
campo_numeracao = janela.findChild(QLineEdit, "txtNumeracao")
rotulo_tamanhos = janela.findChild(QLabel, "label_10")

checkboxes_tamanho = {
    "P": janela.findChild(QCheckBox, "chkTamanhoP"),
    "M": janela.findChild(QCheckBox, "chkTamanhoM"),
    "G": janela.findChild(QCheckBox, "chkTamanhoG"),
    "GG": janela.findChild(QCheckBox, "chkTamanhoGG")
}

botao_cadastrar = janela.findChild(QPushButton, "btnCadastrar")
botao_cadastrar.clicked.connect(salvar_produto)

botao_exibir = janela.findChild(QPushButton, "btnExibirProdutos")
botao_exibir.clicked.connect(abrir_lista_produtos)

botao_cancelar = janela.findChild(QPushButton, "btnCancelarEdicao")
botao_cancelar.clicked.connect(limpar_tela)
botao_cancelar.hide()

botao_excluir = janela.findChild(QPushButton, "btnExcluirProduto")
botao_excluir.clicked.connect(excluir_produto_atual)
botao_excluir.hide()

campo_categoria.currentTextChanged.connect(atualizar_campos_tamanho)
painel_numeracao = None
checks_numeracao = {}
montar_painel_numeracao()
atualizar_campos_tamanho()

botao1 = janela.findChild(QPushButton, "btnImagem1")
botao2 = janela.findChild(QPushButton, "btnImagem2")
botao3 = janela.findChild(QPushButton, "btnImagem3")
botao4 = janela.findChild(QPushButton, "btnImagem4")
botao5 = janela.findChild(QPushButton, "btnImagem5")

botao1.clicked.connect(lambda: selecionar_imagem(1))
botao2.clicked.connect(lambda: selecionar_imagem(2))
botao3.clicked.connect(lambda: selecionar_imagem(3))
botao4.clicked.connect(lambda: selecionar_imagem(4))
botao5.clicked.connect(lambda: selecionar_imagem(5))

janela.show()
sys.exit(app.exec())
