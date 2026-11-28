document.addEventListener("DOMContentLoaded", function() {
    document.querySelectorAll(".vitrine").forEach(function(vitrine) {
        const lista = vitrine.querySelector(".lista-prodts");
        const anterior = vitrine.querySelector(".anterior");
        const proximo = vitrine.querySelector(".proximo");
        if (!lista || !anterior || !proximo) return;

        const avancar = (direcao) => {
            const primeiro = lista.querySelector(".link-categoria");
            if (!primeiro) return;
            const estilo = getComputedStyle(lista);
            const gap = parseFloat(estilo.columnGap || estilo.gap) || 0;
            const larguraPagina = (primeiro.getBoundingClientRect().width * 3) + (gap * 2);
            lista.scrollBy({ left: direcao * larguraPagina, behavior: "smooth" });
        };
        proximo.addEventListener("click", () => avancar(1));
        anterior.addEventListener("click", () => avancar(-1));
    });

    const banner = document.getElementById("banner");
    const linkLogin = document.getElementById("link-login");
    let banners = [{ imagem: "home_page/imgs_banner/promo.png", titulo: "Promoção", link: "#" }];
    let posicao = 0;

    function mostrarBanner() {
        if (!banner || !banners.length) return;
        banner.src = `/RV%20STORE/${banners[posicao].imagem}`;
        banner.alt = banners[posicao].titulo || "Banner";
    }
    function mudarBanner(passo) {
        if (!banners.length) return;
        posicao = (posicao + passo + banners.length) % banners.length;
        mostrarBanner();
    }
    async function carregarBanners() {
        try {
            const resposta = await fetch("/RV%20STORE/api/listar_promocoes.php");
            if (!resposta.ok) throw new Error("Não foi possível carregar os banners");
            const dados = await resposta.json();
            if (Array.isArray(dados) && dados.length) banners = dados;
            posicao = 0;
            mostrarBanner();
        } catch (erro) {
            console.error(erro);
            mostrarBanner();
        }
    }
    async function verificarLogin() {
        if (!linkLogin) return;
        try {
            const resposta = await fetch("/RV%20STORE/index/php/usuario_logado.php");
            const cliente = await resposta.json();
            if (cliente.nome) {
                linkLogin.textContent = `Sair (${cliente.nome})`;
                linkLogin.href = "/RV%20STORE/index/php/sair.php";
                if (cliente.tipo === "adm") {
                    const item = document.createElement("li");
                    item.innerHTML = '<a href="/RV%20STORE/adm/adm.php">Painel ADM</a>';
                    document.querySelector(".nave-list")?.appendChild(item);
                }
            }
        } catch (erro) { console.error(erro); }
    }

    document.getElementById("proximo")?.addEventListener("click", () => mudarBanner(1));
    document.getElementById("anterior")?.addEventListener("click", () => mudarBanner(-1));
    if (banner) {
        banner.style.cursor = "pointer";
        banner.addEventListener("click", () => {
            if (banners[posicao]?.link && banners[posicao].link !== "#") {
                window.location.href = banners[posicao].link;
            }
        });
    }
    
    const listaCat = document.getElementById("lista-categorias");
    const areaCat = document.querySelector(".area-carrossel-categorias");
    if (listaCat && areaCat) {
        const ant = areaCat.querySelector(".seta-cat.anterior");
        const prox = areaCat.querySelector(".seta-cat.proximo");
        const avancarCat = (direcao) => {
            const item = listaCat.querySelector(".link-categoria");
            if (!item) return;
            const estilo = getComputedStyle(listaCat);
            const gap = parseFloat(estilo.columnGap || estilo.gap) || 0;
            const passo = (item.getBoundingClientRect().width * 3) + (gap * 2);
            listaCat.scrollBy({ left: direcao * passo, behavior: "smooth" });
        };
        ant?.addEventListener("click", () => avancarCat(-1));
        prox?.addEventListener("click", () => avancarCat(1));
    }

    carregarBanners();
    verificarLogin();
});
