<?php

session_start();

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../banco/conexao.php";

$pdo = conectar();

$usuarioId = $_SESSION["id"] ?? null;

if (!$usuarioId) {
    http_response_code(401);
    echo json_encode(["sucesso" => false, "mensagem" => "Faça login para usar o carrinho"], JSON_UNESCAPED_UNICODE);
    exit;
}

$acao = $_GET["acao"] ?? $_POST["acao"] ?? "listar";

if ($acao === "listar") {

    $stmt = $pdo->prepare("
        SELECT c.id, c.produto_id, c.tamanho, c.quantidade,
               p.nome, p.preco, p.desconto, p.imagem1
        FROM carrinho c
        INNER JOIN produtos p ON p.id = c.produto_id
        WHERE c.usuario_id = ?
        ORDER BY c.id
    ");
    $stmt->execute([$usuarioId]);
    $itens = $stmt->fetchAll();

    foreach ($itens as &$item) {
        $precoOriginal = (float) $item["preco"];
        $desconto = (float) ($item["desconto"] ?? 0);
        $item["preco"] = ($desconto > 0 && $desconto < $precoOriginal) ? $desconto : $precoOriginal;
        $item["imagem"] = $item["imagem1"];
        unset($item["desconto"], $item["imagem1"]);
    }
    unset($item);

    echo json_encode($itens, JSON_UNESCAPED_UNICODE);

} elseif ($acao === "adicionar") {

    $produtoId = (int) ($_POST["produto_id"] ?? 0);
    $tamanho = trim($_POST["tamanho"] ?? "");
    $quantidade = max(1, (int) ($_POST["quantidade"] ?? 1));

    if ($produtoId <= 0) {
        http_response_code(400);
        echo json_encode(["sucesso" => false, "mensagem" => "Produto inválido"], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $stmt = $pdo->prepare("SELECT id FROM produtos WHERE id = ?");
    $stmt->execute([$produtoId]);
    if (!$stmt->fetch()) {
        http_response_code(404);
        echo json_encode(["sucesso" => false, "mensagem" => "Produto não encontrado"], JSON_UNESCAPED_UNICODE);
        exit;
    }

    $stmt = $pdo->prepare("
        INSERT INTO carrinho (usuario_id, produto_id, tamanho, quantidade)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(usuario_id, produto_id, tamanho) DO UPDATE SET
            quantidade = quantidade + excluded.quantidade
    ");
    $stmt->execute([$usuarioId, $produtoId, $tamanho, $quantidade]);

    echo json_encode(["sucesso" => true, "mensagem" => "Produto adicionado ao carrinho"], JSON_UNESCAPED_UNICODE);

} elseif ($acao === "atualizar") {

    $itemId = (int) ($_POST["id"] ?? 0);
    $quantidade = max(1, (int) ($_POST["quantidade"] ?? 1));

    $stmt = $pdo->prepare("UPDATE carrinho SET quantidade = ? WHERE id = ? AND usuario_id = ?");
    $stmt->execute([$quantidade, $itemId, $usuarioId]);

    if ($stmt->rowCount() === 0) {
        http_response_code(404);
        echo json_encode(["sucesso" => false, "mensagem" => "Item não encontrado"], JSON_UNESCAPED_UNICODE);
        exit;
    }

    echo json_encode(["sucesso" => true], JSON_UNESCAPED_UNICODE);

} elseif ($acao === "remover") {

    $itemId = (int) ($_POST["id"] ?? 0);

    $stmt = $pdo->prepare("DELETE FROM carrinho WHERE id = ? AND usuario_id = ?");
    $stmt->execute([$itemId, $usuarioId]);

    echo json_encode(["sucesso" => true], JSON_UNESCAPED_UNICODE);

} elseif ($acao === "limpar") {

    $stmt = $pdo->prepare("DELETE FROM carrinho WHERE usuario_id = ?");
    $stmt->execute([$usuarioId]);

    echo json_encode(["sucesso" => true], JSON_UNESCAPED_UNICODE);

} else {

    http_response_code(400);
    echo json_encode(["sucesso" => false, "mensagem" => "Ação inválida"], JSON_UNESCAPED_UNICODE);

}
