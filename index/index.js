const formulario = document.getElementById("form-login");
const mensagem = document.getElementById("mensagem");

formulario.addEventListener("submit", async function(evento) {

    evento.preventDefault();

    const resposta = await fetch("php/login.php", {
        method: "POST",
        body: new FormData(formulario)
    });

    const dados = await resposta.json();

    mensagem.textContent = dados.mensagem;

    if (dados.sucesso) {
        window.location.href = dados.tipo === "adm" ? "../adm/adm.php" : "../home_page/home.html";
    }

});
