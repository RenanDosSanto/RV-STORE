const areaProduto = document.getElementById("vitrine_produto");
const idProduto = new URLSearchParams(window.location.search).get("id");
const categoriasRoupa = ['Camiseta', 'Blusa', 'Calça', 'Camisas', 'Regatas', 'Tops e Croppeds', 'Bodys', 'Moletons', 'Casacos e Jaquetas', 'Blazers', 'Suéteres e Tricôs', 'Shorts', 'Bermudas', 'Saias', 'Leggings', 'Calças Jeans', 'Calças de Alfaiataria', 'Calças Cargo', 'Calças Jogger', 'Vestidos', 'Macacões e Macaquinhos', 'Conjuntos', 'Macacões Jeans', 'Vestidos de Festa', 'Vestidos Casuais', 'Pijamas', 'Moda Fitness', 'Leggings Fitness', 'Tops Esportivos', 'Shorts Fitness', 'Roupas de Compressão', 'Moda Masculina', 'Moda Feminina', 'Moda Infantil', 'Moda Unissex', 'Moda Plus Size', 'Moda Casual', 'Moda Social', 'Moda Esportiva', 'Moda de Inverno', 'Moda de Verão', 'Roupas de Festa', 'Roupas de Trabalho', 'Moda Praia', 'Biquínis e Maiôs', 'Sungas e Saídas de Praia', 'Camisa'];
const categoriasCalcado = ['Calçados', 'Calcados', 'Tênis', 'Tenis', 'Sandálias e Rasteirinhas', 'Botas e Coturnos', 'Sapatos Sociais e Scarpins', 'Chinelos e Slides', 'Mocassins e Sapatilhas', 'Tênis Casuais', 'Tênis Esportivos', 'Papetes', 'Alpargatas'];

function exigeSelecaoTamanho(categoria) {
    const c = (categoria || "").trim();
    return categoriasRoupa.includes(c) || categoriasCalcado.includes(c);
}

function ehCalcado(categoria) {
    const c = (categoria || "").trim();
    return categoriasCalcado.includes(c);
}

function rotuloTamanho(categoria) {
    return ehCalcado(categoria) ? "Numeração" : "Tamanho";
}

function listaTamanhosDoProduto(produto) {
    const brutos = (produto.tamanhos || "").split(",").map(t => t.trim()).filter(Boolean);
    if (brutos.length) return brutos;
    if (ehCalcado(produto.categoria)) return [];
    return ["P", "M", "G", "GG"];
}

async function carregarProduto() {
    if (!idProduto) {
        areaProduto.textContent = "Produto não informado.";
        return;
    }
    try {
        const resposta = await fetch(`/RV%20STORE/api/buscar_produto.php?id=${encodeURIComponent(idProduto)}`);
        const produto = await resposta.json();
        if (!resposta.ok || produto.erro) throw new Error(produto.erro || "Produto não encontrado.");

        const emPromocao = Number(produto.desconto) > 0 && Number(produto.desconto) < Number(produto.preco);
        const precoFinal = emPromocao ? Number(produto.desconto) : Number(produto.preco);

        const exigeTamanho = exigeSelecaoTamanho(produto.categoria);
        const tamanhos = listaTamanhosDoProduto(produto);
        const labelTam = rotuloTamanho(produto.categoria);

        // Coleta apenas imagens cadastradas (imagem1 a imagem5)
        const imagens = [produto.imagem1, produto.imagem2, produto.imagem3, produto.imagem4, produto.imagem5]
            .map(img => (img || "").trim())
            .filter(Boolean);
        const imagemPrincipal = imagens[0] || "";

        let htmlTamanhos = "";
        if (exigeTamanho) {
            if (!tamanhos.length) {
                htmlTamanhos = `<div class="campo-tamanho"><label>${labelTam}</label><p class="mensagem">Nenhuma numeração/tamanho disponível para este produto.</p></div>`;
            } else {
                htmlTamanhos = `<div class="campo-tamanho"><label>${labelTam}</label><div class="tamanhos" id="grupo-tamanhos">${tamanhos.map(t => `<button type="button" class="btn-tamanho" data-tamanho="${t}">${t}</button>`).join("")}</div></div>`;
            }
        }

        const htmlMiniaturas = imagens.length > 1
            ? `<div class="galeria-miniaturas">${imagens.map((img, i) =>
                `<button type="button" class="galeria-thumb${i === 0 ? " ativa" : ""}" data-src="/RV%20STORE/${img}" aria-label="Imagem ${i + 1}">
                    <img src="/RV%20STORE/${img}" alt="${produto.nome} - foto ${i + 1}">
                </button>`
              ).join("")}</div>`
            : "";

        areaProduto.innerHTML = `
            <div class="detalhe-produto">
                <div class="galeria-produto">
                    <div class="galeria-principal">
                        <img id="imagem-principal" src="/RV%20STORE/${imagemPrincipal}" alt="${produto.nome}">
                    </div>
                    ${htmlMiniaturas}
                </div>
                <div class="detalhe-info">
                    <h1>${produto.nome}</h1>
                    <p>${produto.descricao || ""}</p>
                    <p class="preco-produto">${emPromocao ? `<s>R$ ${Number(produto.preco).toFixed(2).replace(".", ",")}</s> ` : ""}R$ ${precoFinal.toFixed(2).replace(".", ",")}</p>
                    ${htmlTamanhos}
                    <div class="campo-tamanho"><label for="quantidade">Quantidade</label><input class="quantidade" id="quantidade" type="number" min="1" max="${Math.max(1, Number(produto.estoque) || 1)}" value="1"></div>
                    <button class="botao-carrinho" id="adicionar-carrinho">🛒 Adicionar ao carrinho</button>
                    <p class="mensagem" id="mensagem"></p>
                </div>
            </div>`;

        // Troca a imagem principal ao clicar na miniatura
        if (imagens.length > 1) {
            const imgPrincipalEl = document.getElementById("imagem-principal");
            document.querySelectorAll(".galeria-thumb").forEach(thumb => {
                thumb.addEventListener("click", () => {
                    imgPrincipalEl.src = thumb.dataset.src;
                    document.querySelectorAll(".galeria-thumb").forEach(t => t.classList.remove("ativa"));
                    thumb.classList.add("ativa");
                });
            });
        }

        let tamanhoSelecionado = "";
        if (exigeTamanho && tamanhos.length) {
            document.querySelectorAll(".btn-tamanho").forEach(btn => {
                btn.addEventListener("click", () => {
                    document.querySelectorAll(".btn-tamanho").forEach(b => b.classList.remove("selecionado"));
                    btn.classList.add("selecionado");
                    tamanhoSelecionado = btn.dataset.tamanho;
                });
            });
        }

        document.getElementById("adicionar-carrinho").addEventListener("click", async () => {
            const quantidade = Math.max(1, Number(document.getElementById("quantidade").value) || 1);
            if (exigeTamanho) {
                if (!tamanhos.length) {
                    document.getElementById("mensagem").textContent = `Não há ${labelTam.toLowerCase()} disponível para este produto.`;
                    return;
                }
                if (!tamanhoSelecionado) {
                    document.getElementById("mensagem").textContent = `Selecione ${ehCalcado(produto.categoria) ? "uma numeração" : "um tamanho"}.`;
                    return;
                }
            }
            const form = new FormData();
            form.append("acao", "adicionar");
            form.append("produto_id", produto.id);
            form.append("tamanho", tamanhoSelecionado);
            form.append("quantidade", quantidade);
            try {
                const resp = await fetch("/RV%20STORE/api/carrinho.php", { method: "POST", body: form, credentials: "same-origin" });
                const dados = await resp.json();
                if (resp.status === 401) {
                    document.getElementById("mensagem").textContent = "Faça login para adicionar ao carrinho.";
                } else {
                    document.getElementById("mensagem").textContent = dados.mensagem || (dados.sucesso ? "Produto adicionado ao carrinho!" : "Não foi possível adicionar.");
                }
            } catch (e) {
                document.getElementById("mensagem").textContent = "Erro ao adicionar ao carrinho.";
            }
        });
    } catch (erro) {
        areaProduto.textContent = erro.message;
    }
}
carregarProduto();
