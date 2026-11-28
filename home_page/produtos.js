async function carregarProdutos(url, vitrine) {
    if (!vitrine) return;
    try {
        const resposta = await fetch(url);
        if (!resposta.ok) throw new Error("Erro ao buscar produtos");
        const produtos = await resposta.json();
        vitrine.innerHTML = "";

        produtos.forEach(produto => {
            const link = document.createElement("a");
            link.href = `/RV%20STORE/Produtos/Compra/compra.html?id=${produto.id}`;
            link.className = "link-categoria";
            link.style.textDecoration = "none";
            link.innerHTML = `
                <div class="produto">
                    <img src="/RV%20STORE/${produto.imagem1}" alt="${produto.nome}">
                    <h3>${produto.nome}</h3>
                    <p class="preco">R$ ${Number(produto.preco).toFixed(2).replace(".", ",")}</p>
                    <p class="descricao">${produto.descricao || ""}</p>
                    <span class="icone-comprar" aria-label="Ver produto e adicionar ao carrinho" title="Ver produto e adicionar ao carrinho">🛒</span>
                </div>`;
            vitrine.appendChild(link);
        });
    } catch (erro) {
        console.error(erro);
        vitrine.innerHTML = "<p>Não foi possível carregar os produtos.</p>";
    }
}

carregarProdutos("/RV%20STORE/api/listar_novidades.php", document.getElementById("vitrine-novidades"));
carregarProdutos("/RV%20STORE/api/listar_produtos_calcados.php", document.getElementById("vitrine-calcados"));
carregarProdutos("/RV%20STORE/api/listar_produtos_camisetas.php", document.getElementById("vitrine-camisetas"));
carregarProdutos("/RV%20STORE/api/listar_produtos_blusas.php", document.getElementById("vitrine-blusas"));