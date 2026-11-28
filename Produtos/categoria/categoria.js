const params = new URLSearchParams(window.location.search);
const categoria = (params.get("categoria") || "").trim();
const vitrine = document.getElementById("vitrine-categoria");
const titulo = document.getElementById("titulo-categoria");
const subtitulo = document.getElementById("subtitulo-categoria");

titulo.textContent = categoria || "Categoria";
document.title = (categoria || "Categoria") + " - RV Store";

async function carregar() {
    if (!categoria) {
        vitrine.innerHTML = "<p class=\"vazio\">Categoria não informada.</p>";
        return;
    }
    try {
        const resp = await fetch("/RV%20STORE/api/listar_produtos_categoria.php?categoria=" + encodeURIComponent(categoria));
        const produtos = await resp.json();
        if (!Array.isArray(produtos) || !produtos.length) {
            vitrine.innerHTML = "<p class=\"vazio\">Nenhum produto nesta categoria ainda.</p>";
            subtitulo.textContent = "0 produtos";
            return;
        }
        subtitulo.textContent = produtos.length + (produtos.length === 1 ? " produto" : " produtos");
        vitrine.innerHTML = produtos.map(produto => {
            const emPromo = Number(produto.desconto) > 0 && Number(produto.desconto) < Number(produto.preco);
            const preco = emPromo ? Number(produto.desconto) : Number(produto.preco);
            const pct = emPromo ? Math.round((1 - Number(produto.desconto) / Number(produto.preco)) * 100) : 0;
            return `
            <a class="card-produto" href="/RV%20STORE/Produtos/Compra/compra.html?id=${produto.id}">
                <div class="card-img">
                    ${emPromo ? `<span class="selo">-${pct}%</span>` : ""}
                    <img src="/RV%20STORE/${produto.imagem1 || ""}" alt="${produto.nome}">
                </div>
                <h3>${produto.nome}</h3>
                <p class="precos">
                    ${emPromo ? `<span class="preco-antigo">R$ ${Number(produto.preco).toFixed(2).replace(".", ",")}</span>` : ""}
                    <span class="preco">R$ ${preco.toFixed(2).replace(".", ",")}</span>
                </p>
            </a>`;
        }).join("");
    } catch (e) {
        vitrine.innerHTML = "<p class=\"vazio\">Não foi possível carregar os produtos.</p>";
    }
}
carregar();
