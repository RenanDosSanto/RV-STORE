(function () {
    const input = document.getElementById("campo-busca");
    const painel = document.getElementById("resultados-busca");
    if (!input || !painel) return;

    let timer = null;

    function moeda(v) {
        return "R$ " + Number(v).toFixed(2).replace(".", ",");
    }

    function fechar() {
        painel.classList.remove("aberto");
        painel.innerHTML = "";
    }

    function linkCategoria(nome) {
        const especiais = {
            Camisetas: "/RV%20STORE/Produtos/Camisetas/camisetas.html",
            Camiseta: "/RV%20STORE/Produtos/Camisetas/camisetas.html",
            Blusas: "/RV%20STORE/Produtos/Blusas/blusas.html",
            Blusa: "/RV%20STORE/Produtos/Blusas/blusas.html",
            Calçados: "/RV%20STORE/Produtos/Calcados/calcados.html"
        };
        if (especiais[nome]) return especiais[nome];
        return "/RV%20STORE/Produtos/categoria/categoria.html?categoria=" + encodeURIComponent(nome);
    }

    async function buscar(q) {
        if (!q.trim()) {
            fechar();
            return;
        }
        try {
            const resp = await fetch("/RV%20STORE/api/buscar.php?q=" + encodeURIComponent(q.trim()));
            const dados = await resp.json();
            const produtos = dados.produtos || [];
            const categorias = dados.categorias || [];
            if (!produtos.length && !categorias.length) {
                painel.innerHTML = '<div class="busca-vazio">Nenhum resultado para \"' + q.replace(/</g, "") + '\"</div>';
                painel.classList.add("aberto");
                return;
            }
            let html = "";
            if (categorias.length) {
                html += '<div class="busca-grupo"><p class="busca-titulo">Categorias</p>';
                categorias.forEach(c => {
                    html += '<a class="busca-item cat" href="' + linkCategoria(c) + '"><span class="busca-nome">' + c + '</span><span class="busca-meta">Categoria</span></a>';
                });
                html += "</div>";
            }
            if (produtos.length) {
                html += '<div class="busca-grupo"><p class="busca-titulo">Produtos</p>';
                produtos.forEach(p => {
                    const preco = Number(p.desconto) > 0 && Number(p.desconto) < Number(p.preco) ? Number(p.desconto) : Number(p.preco);
                    html += '<a class="busca-item prod" href="/RV%20STORE/Produtos/Compra/compra.html?id=' + p.id + '">' +
                        '<img src="/RV%20STORE/' + (p.imagem1 || "") + '" alt="">' +
                        '<div><span class="busca-nome">' + p.nome + '</span>' +
                        '<span class="busca-meta">' + (p.categoria || "") + ' · ' + moeda(preco) + '</span></div></a>';
                });
                html += "</div>";
            }
            painel.innerHTML = html;
            painel.classList.add("aberto");
        } catch (e) {
            painel.innerHTML = '<div class="busca-vazio">Não foi possível buscar agora.</div>';
            painel.classList.add("aberto");
        }
    }

    input.addEventListener("input", () => {
        clearTimeout(timer);
        timer = setTimeout(() => buscar(input.value), 220);
    });
    input.addEventListener("focus", () => {
        if (input.value.trim()) buscar(input.value);
    });
    document.addEventListener("click", (e) => {
        if (!e.target.closest(".busca-box")) fechar();
    });
    input.addEventListener("keydown", (e) => {
        if (e.key === "Escape") fechar();
    });
})();
