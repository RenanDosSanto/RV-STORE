<?php

header("Content-Type: application/json; charset=UTF-8");

require __DIR__ . "/../banco/conexao.php";

$pdo = conectar();
$q = trim($_GET["q"] ?? "");

if (mb_strlen($q) < 1) {
    echo json_encode(["produtos" => [], "categorias" => []], JSON_UNESCAPED_UNICODE);
    exit;
}

$termo = "%" . $q . "%";

$stmt = $pdo->prepare(
    "SELECT id, nome, preco, desconto, categoria, imagem1
     FROM produtos
     WHERE nome LIKE ? OR descricao LIKE ? OR categoria LIKE ?
     ORDER BY
       CASE WHEN nome LIKE ? THEN 0 WHEN categoria LIKE ? THEN 1 ELSE 2 END,
       id DESC
     LIMIT 12"
);
$exato = $q . "%";
$stmt->execute([$termo, $termo, $termo, $exato, $exato]);
$produtos = $stmt->fetchAll();

$categoriasBase = [
    "Camiseta", "Camisetas", "Blusa", "Blusas", "Calça", "Calças", "Calçados",
    "Camisas", "Regatas", "Tops e Croppeds", "Bodys", "Moletons", "Casacos e Jaquetas",
    "Blazers", "Suéteres e Tricôs", "Shorts", "Bermudas", "Saias", "Leggings",
    "Calças Jeans", "Calças de Alfaiataria", "Calças Cargo", "Calças Jogger",
    "Vestidos", "Macacões e Macaquinhos", "Conjuntos", "Macacões Jeans",
    "Vestidos de Festa", "Vestidos Casuais", "Lingeries e Cuecas", "Pijamas", "Meias",
    "Biquínis e Maiôs", "Sungas e Saídas de Praia", "Moda Fitness", "Leggings Fitness",
    "Tops Esportivos", "Shorts Fitness", "Roupas de Compressão", "Tênis",
    "Sandálias e Rasteirinhas", "Botas e Coturnos", "Sapatos Sociais e Scarpins",
    "Chinelos e Slides", "Mocassins e Sapatilhas", "Tênis Casuais", "Tênis Esportivos",
    "Papetes", "Alpargatas", "Bolsas e Mochilas", "Cintos", "Bonés e Chapéus",
    "Carteiras", "Óculos e Relógios", "Bijuterias e Semijoias", "Colares", "Pulseiras",
    "Brincos", "Anéis", "Lenços e Echarpes", "Necessaires", "Moda Masculina",
    "Moda Feminina", "Moda Infantil", "Moda Unissex", "Moda Plus Size", "Moda Casual",
    "Moda Social", "Moda Esportiva", "Moda de Inverno", "Moda de Verão",
    "Roupas de Festa", "Roupas de Trabalho", "Moda Praia"
];

$qLower = mb_strtolower($q);
$categorias = [];
foreach ($categoriasBase as $cat) {
    if (mb_stripos($cat, $q) !== false) {
        $categorias[] = $cat;
    }
    if (count($categorias) >= 8) {
        break;
    }
}

echo json_encode([
    "produtos" => $produtos,
    "categorias" => $categorias
], JSON_UNESCAPED_UNICODE);
