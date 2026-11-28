const botoes = document.querySelectorAll(".btn-tela");
const mensagem = document.getElementById("mensagem");

botoes.forEach(function(botao) {

    botao.addEventListener("click", async function() {

        botao.disabled = true;
        mensagem.className = "";
        mensagem.textContent = "Abrindo...";

        try {

            const resposta = await fetch("abrir_tela.php", {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-Requested-With": "fetch"
                },
                body: new URLSearchParams({ tela: botao.dataset.tela })
            });

            if (resposta.status === 401) {
                window.location.href = "../index/index.html";
                return;
            }

            const dados = await resposta.json();

            mensagem.textContent = dados.mensagem;
            mensagem.className = dados.sucesso ? "ok" : "erro";

        } catch (erro) {

            mensagem.textContent = "Não foi possível se comunicar com o servidor.";
            mensagem.className = "erro";

        } finally {

            setTimeout(function() { botao.disabled = false; }, 2500);

        }

    });

});
