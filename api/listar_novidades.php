<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../banco/conexao.php";

$pdo = conectar();

$produtos = $pdo->query("SELECT * FROM produtos ORDER BY criado_em DESC, id DESC LIMIT 10")->fetchAll();

echo json_encode($produtos, JSON_UNESCAPED_UNICODE);
