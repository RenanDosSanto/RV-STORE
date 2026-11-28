<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/verificar_adm.php";
require __DIR__ . "/config_adm.php";

exigir_adm(true);

if ($_SERVER["REQUEST_METHOD"] !== "POST" || ($_SERVER["HTTP_X_REQUESTED_WITH"] ?? "") !== "fetch") {
    http_response_code(403);
    echo json_encode(["sucesso" => false, "mensagem" => "Requisição não permitida"], JSON_UNESCAPED_UNICODE);
    exit;
}

$tela = $_POST["tela"] ?? "";

if (!isset($TELAS[$tela])) {
    http_response_code(400);
    echo json_encode(["sucesso" => false, "mensagem" => "Tela desconhecida"], JSON_UNESCAPED_UNICODE);
    exit;
}

$script = realpath(__DIR__ . "/../" . $TELAS[$tela]["script"]);

if ($script === false || !is_file($script)) {
    http_response_code(404);
    echo json_encode(["sucesso" => false, "mensagem" => "Arquivo da tela não encontrado: " . $TELAS[$tela]["script"]], JSON_UNESCAPED_UNICODE);
    exit;
}

$pasta = dirname($script);
$log = __DIR__ . DIRECTORY_SEPARATOR . "launcher.log";
$windows = stripos(PHP_OS_FAMILY, "Windows") === 0;

if ($windows) {

    $comando = 'start "" /D ' . escapeshellarg($pasta) . ' /B ' . escapeshellarg($PYTHON_WINDOWS)
             . ' ' . escapeshellarg($script) . ' >> ' . escapeshellarg($log) . ' 2>&1';

    pclose(popen($comando, "r"));

} else {

    $comando = 'cd ' . escapeshellarg($pasta) . ' && nohup ' . escapeshellarg($PYTHON_UNIX)
             . ' ' . escapeshellarg($script) . ' >> ' . escapeshellarg($log) . ' 2>&1 &';

    exec($comando);

}

echo json_encode(["sucesso" => true, "mensagem" => "Abrindo a tela de " . $TELAS[$tela]["nome"] . "..."], JSON_UNESCAPED_UNICODE);
