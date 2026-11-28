<?php

function conectar() {

    $pdo = new PDO("sqlite:" . __DIR__ . "/rv_store.db", null, null, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC
    ]);

    $pdo->exec("PRAGMA foreign_keys = ON");
    $pdo->exec(file_get_contents(__DIR__ . "/schema.sql"));

    return $pdo;

}
