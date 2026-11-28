const vitrine = document.getElementById("vitrine-promocoes");
const contador = document.getElementById("contador-promocoes");
let todosProdutos = [];
let filtroMin = 0;

function pctDesconto(produto) {
    const preco = Number(produto.preco);
    const desconto = Number(produto.desconto);
    if (!(desconto > 0 && desconto < preco)) return 0;
    return Math.round((1 - desconto / preco) * 100);
}

function moeda(v) {
    return "R$ " + Number(v).toFixed(2).replace(".", ",");
}

function renderizar() {
    const lista = todosProdutos.filter(p => pctDesconto(p) >= filtroMin);
    contador.textContent = lista.length
        ? lista.length + (lista.length === 1 ? " produto em promoção" : " produtos em promoção")
        : "Nenhuma promoção encontrada neste filtro.";
    vitrine.innerHTML = "";
    if (!lista.length) {
        vitrine.innerHTML = '<p class="vazio-promo">Não há produtos com desconto neste filtro.</p>';
        return;
    }
    lista.forEach(produto => {
        const pct = pctDesconto(produto);
        const card = document.createElement("a");
        card.className = "card-promo";
        card.href = "/RV%20STORE/Produtos/Compra/compra.html?id=" + produto.id;
        card.innerHTML = `
            <div class="card-promo-img">
                <span class="badge-desconto">-${pct}%</span>
                <img src="/RV%20STORE/${produto.imagem1 || ""}" alt="${produto.nome}">
            </div>
            <div class="card-promo-body">
                <p class="card-cat">${produto.categoria || ""}</p>
                <h3>${produto.nome}</h3>
                <p class="card-desc">${produto.descricao || ""}</p>
                <div class="card-precos">
                    <span class="preco-de">${moeda(produto.preco)}</span>
                    <span class="preco-por">${moeda(produto.desconto)}</span>
                </div>
                <span class="card-cta">Ver produto</span>
            </div>`;
        vitrine.appendChild(card);
    });
}

async function carregarPromocoes() {
    try {
        const resposta = await fetch("/RV%20STORE/api/listar_produtos_promocao.php");
        const produtos = await resposta.json();
        todosProdutos = Array.isArray(produtos) ? produtos : [];
        renderizar();
    } catch (e) {
        vitrine.innerHTML = '<p class="vazio-promo">Não foi possível carregar as promoções.</p>';
    }
}

document.querySelectorAll("#filtros-faixa .chip").forEach(chip => {
    chip.addEventListener("click", () => {
        document.querySelectorAll("#filtros-faixa .chip").forEach(c => c.classList.remove("ativo"));
        chip.classList.add("ativo");
        filtroMin = Number(chip.dataset.min) || 0;
        renderizar();
    });
});

carregarPromocoes();
