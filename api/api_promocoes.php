<?php
header('Content-Type: application/json; charset=utf-8');

require __DIR__ . '/../banco/conexao.php';

$pdo = conectar();

$sql = "SELECT b.titulo, b.link, '../imgs_promocoes/' || i.arquivo AS imagem
        FROM banners b
        JOIN imagens i ON i.id = b.imagem_id
        WHERE b.ativo = 1
          AND b.data_inicio <= date('now', 'localtime')
          AND (b.data_fim IS NULL OR b.data_fim >= date('now', 'localtime'))
        ORDER BY b.ordem, b.id";

echo json_encode($pdo->query($sql)->fetchAll(), JSON_UNESCAPED_UNICODE);
