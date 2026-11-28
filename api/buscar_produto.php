<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../banco/conexao.php";

$pdo = conectar();

$stmt = $pdo->prepare("SELECT * FROM produtos WHERE id = ?");
$stmt->execute([$_GET["id"] ?? null]);

$produto = $stmt->fetch();

if ($produto) {

    echo json_encode($produto, JSON_UNESCAPED_UNICODE);

} else {

    http_response_code(404);
    echo json_encode(["erro" => "Produto não encontrado"], JSON_UNESCAPED_UNICODE);

}
