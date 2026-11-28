const vitrine = document.getElementById("vitrine-produtos");

async function carregarProdutos() {


        const resposta = await fetch("/RV%20STORE/api/listar_produtos_camisetas.php");
        const produtos = await resposta.json();

        vitrine.innerHTML = "";

        produtos.forEach(produto => {

            vitrine.innerHTML += `
                <a href="/RV%20STORE/Produtos/Compra/compra.html?id=${produto.id}" 
                   class="link-categoria" 
                   style="text-decoration: none;">

                    <div class="produto">

                        <img src="/RV%20STORE/${produto.imagem1}" alt="${produto.nome}">

                        <h2>${produto.nome}</h2>

                        <p class="preco">R$ ${Number(produto.preco).toFixed(2).replace(".", ",")}</p>

                        <p class="descricao">${produto.descricao}</p>

                    </div>

                </a>
            `;

        });


}

carregarProdutos();