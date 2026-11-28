const formulario = document.getElementById("form-cadastro");
const mensagem = document.getElementById("mensagem");

formulario.addEventListener("submit", async function(evento) {

    evento.preventDefault();

    if (formulario.senha.value !== formulario.confirmar.value) {
        mensagem.textContent = "As senhas não conferem";
        return;
    }

    const resposta = await fetch("php/cadastro.php", {
        method: "POST",
        body: new FormData(formulario)
    });

    const dados = await resposta.json();

    mensagem.textContent = dados.mensagem;

    if (dados.sucesso) {
        alert(dados.mensagem);
        window.location.href = "index.html";
    }

});
