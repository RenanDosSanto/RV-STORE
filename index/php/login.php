<?php

session_start();

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../../banco/conexao.php";

$pdo = conectar();

$login = $_POST["login"] ?? "";
$senhaDigitada = $_POST["senha"] ?? "";

$stmt = $pdo->prepare("SELECT id, nome, senha, tipo FROM usuarios WHERE login = ?");
$stmt->execute([$login]);

$cliente = $stmt->fetch();

if ($cliente && password_verify($senhaDigitada, $cliente["senha"])) {

    session_regenerate_id(true);
    $_SESSION["id"] = (int) $cliente["id"];
    $_SESSION["nome"] = $cliente["nome"];
    $_SESSION["tipo"] = $cliente["tipo"];

    echo json_encode(["sucesso" => true, "mensagem" => "Login realizado com sucesso", "tipo" => $cliente["tipo"]], JSON_UNESCAPED_UNICODE);

} else {

    http_response_code(401);
    echo json_encode(["sucesso" => false, "mensagem" => "Login ou senha incorretos"], JSON_UNESCAPED_UNICODE);

}
