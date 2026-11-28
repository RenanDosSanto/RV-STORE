const listaCarrinho = document.getElementById("itens-carrinho");
const totalCarrinho = document.getElementById("total-carrinho");

function moeda(valor) {
    return Number(valor).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

async function carregarCarrinho() {
    try {
        const resposta = await fetch("/RV%20STORE/api/carrinho.php?acao=listar", { credentials: "same-origin" });
        if (resposta.status === 401) {
            listaCarrinho.innerHTML = "<p>Faça login para ver seu carrinho.</p>";
            totalCarrinho.textContent = moeda(0);
            return;
        }
        const itens = await resposta.json();
        renderizarCarrinho(Array.isArray(itens) ? itens : []);
    } catch (e) {
        listaCarrinho.innerHTML = "<p>Não foi possível carregar o carrinho.</p>";
        totalCarrinho.textContent = moeda(0);
    }
}

function renderizarCarrinho(itens) {
    listaCarrinho.innerHTML = "";
    if (!itens.length) {
        listaCarrinho.innerHTML = "<p>Seu carrinho está vazio.</p>";
        totalCarrinho.textContent = moeda(0);
        return;
    }
    itens.forEach(item => {
        const linha = document.createElement("article");
        linha.className = "item-carrinho";
        const textoTamanho = item.tamanho ? (`${/^\d+$/.test(String(item.tamanho)) ? "Numeração" : "Tamanho"}: ${item.tamanho} · `) : "";
        linha.innerHTML = `
            <img src="/RV%20STORE/${item.imagem || ""}" alt="${item.nome}">
            <div>
                <h3>${item.nome}</h3>
                <p>${textoTamanho}${moeda(item.preco)}</p>
                <label>Qtd. <input type="number" min="1" value="${item.quantidade}" data-id="${item.id}"></label>
            </div>
            <div class="acoes">
                <strong>${moeda(item.preco * item.quantidade)}</strong><br>
                <button class="remover" data-id="${item.id}">Remover</button>
            </div>`;
        listaCarrinho.appendChild(linha);
    });
    totalCarrinho.textContent = moeda(itens.reduce((soma, item) => soma + item.preco * item.quantidade, 0));

    listaCarrinho.querySelectorAll("input[data-id]").forEach(campo => {
        campo.addEventListener("change", async () => {
            const form = new FormData();
            form.append("acao", "atualizar");
            form.append("id", campo.dataset.id);
            form.append("quantidade", Math.max(1, Number(campo.value) || 1));
            await fetch("/RV%20STORE/api/carrinho.php", { method: "POST", body: form, credentials: "same-origin" });
            carregarCarrinho();
        });
    });
    listaCarrinho.querySelectorAll("button.remover[data-id]").forEach(botao => {
        botao.addEventListener("click", async () => {
            const form = new FormData();
            form.append("acao", "remover");
            form.append("id", botao.dataset.id);
            await fetch("/RV%20STORE/api/carrinho.php", { method: "POST", body: form, credentials: "same-origin" });
            carregarCarrinho();
        });
    });
}

document.getElementById("limpar-carrinho").addEventListener("click", async () => {
    const form = new FormData();
    form.append("acao", "limpar");
    await fetch("/RV%20STORE/api/carrinho.php", { method: "POST", body: form, credentials: "same-origin" });
    carregarCarrinho();
});

carregarCarrinho();
