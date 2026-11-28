<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../../banco/conexao.php";

$pdo = conectar();

$nome = trim($_POST["nome"] ?? "");
$login = trim($_POST["login"] ?? "");
$senhaDigitada = $_POST["senha"] ?? "";

if ($nome === "" || $login === "" || strlen($senhaDigitada) < 4) {

    http_response_code(400);
    echo json_encode(["sucesso" => false, "mensagem" => "Preencha todos os campos. A senha precisa ter 4 caracteres ou mais"], JSON_UNESCAPED_UNICODE);
    exit;

}

$hash = password_hash($senhaDigitada, PASSWORD_DEFAULT);

try {

    $stmt = $pdo->prepare("INSERT INTO usuarios (nome, login, senha) VALUES (?, ?, ?)");
    $stmt->execute([$nome, $login, $hash]);

    echo json_encode(["sucesso" => true, "mensagem" => "Conta cadastrada com sucesso!"], JSON_UNESCAPED_UNICODE);

} catch (PDOException $erro) {

    $loginRepetido = str_contains($erro->getMessage(), "UNIQUE");

    http_response_code($loginRepetido ? 409 : 500);
    echo json_encode(["sucesso" => false, "mensagem" => $loginRepetido ? "Esse login já está em uso" : "Não foi possível cadastrar a conta"], JSON_UNESCAPED_UNICODE);

}
