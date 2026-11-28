<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../banco/conexao.php";

try {

    $pdo = conectar();

    $sql = "SELECT b.id, b.titulo, COALESCE(b.link, '#') AS link,
                   'QTdesing/imgs_promocoes/' || i.arquivo AS imagem
            FROM banners b
            INNER JOIN imagens i ON i.id = b.imagem_id
            WHERE b.ativo = 1
              AND b.data_inicio <= date('now', 'localtime')
              AND (b.data_fim IS NULL OR b.data_fim >= date('now', 'localtime'))
            ORDER BY b.ordem, b.id";

    echo json_encode($pdo->query($sql)->fetchAll(), JSON_UNESCAPED_UNICODE);

} catch (PDOException $erro) {

    http_response_code(500);
    echo json_encode(["erro" => "Falha na conexão com o banco de dados"], JSON_UNESCAPED_UNICODE);

}
