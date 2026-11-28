<?php

if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

require_once __DIR__ . "/../banco/conexao.php";

function exigir_adm($modoJson = false) {

    $nome = null;
    $id = $_SESSION["id"] ?? null;

    if ($id) {

        $pdo = conectar();

        $stmt = $pdo->prepare("SELECT nome, tipo FROM usuarios WHERE id = ?");
        $stmt->execute([$id]);

        $usuario = $stmt->fetch();

        if ($usuario && $usuario["tipo"] === "adm") {
            $nome = $usuario["nome"];
        }

    }

    if ($nome === null) {

        if ($modoJson) {
            http_response_code(401);
            echo json_encode(["sucesso" => false, "mensagem" => "Acesso restrito a administradores"], JSON_UNESCAPED_UNICODE);
        } else {
            header("Location: ../index/index.html");
        }

        exit;

    }

    return $nome;

}
