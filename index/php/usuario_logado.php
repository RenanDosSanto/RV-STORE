<?php

session_start();

header("Content-Type: application/json; charset=UTF-8");

echo json_encode([
    "nome" => $_SESSION["nome"] ?? null,
    "tipo" => $_SESSION["tipo"] ?? null
], JSON_UNESCAPED_UNICODE);
