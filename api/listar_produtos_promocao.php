<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../banco/conexao.php";

$pdo = conectar();

$produtos = $pdo->query("SELECT * FROM produtos WHERE desconto IS NOT NULL AND desconto > 0 AND desconto < preco ORDER BY criado_em DESC, id DESC")->fetchAll();

echo json_encode($produtos, JSON_UNESCAPED_UNICODE);
