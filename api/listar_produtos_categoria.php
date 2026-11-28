<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../banco/conexao.php";

$pdo = conectar();

$categoria = trim($_GET["categoria"] ?? "");

if ($categoria === "") {
    echo json_encode([], JSON_UNESCAPED_UNICODE);
    exit;
}

$stmt = $pdo->prepare("SELECT * FROM produtos WHERE categoria = ? ORDER BY id DESC");
$stmt->execute([$categoria]);
echo json_encode($stmt->fetchAll(), JSON_UNESCAPED_UNICODE);
