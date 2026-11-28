<?php

require __DIR__ . "/verificar_adm.php";
require __DIR__ . "/config_adm.php";
require_once __DIR__ . "/../banco/conexao.php";

$nomeAdm = exigir_adm();
$pdo = conectar();

$totalProdutos = (int) $pdo->query("SELECT COUNT(*) FROM produtos")->fetchColumn();
$totalUsuarios = (int) $pdo->query("SELECT COUNT(*) FROM usuarios")->fetchColumn();
$totalAdms = (int) $pdo->query("SELECT COUNT(*) FROM usuarios WHERE tipo = 'adm'")->fetchColumn();
$totalClientes = max(0, $totalUsuarios - $totalAdms);
$totalBanners = (int) $pdo->query("SELECT COUNT(*) FROM banners")->fetchColumn();

$porCategoria = $pdo->query(
    "SELECT COALESCE(NULLIF(TRIM(categoria), ''), 'Sem categoria') AS categoria, COUNT(*) AS total
     FROM produtos GROUP BY COALESCE(NULLIF(TRIM(categoria), ''), 'Sem categoria')
     ORDER BY total DESC"
)->fetchAll();

$recentes = $pdo->query(
    "SELECT id, nome, categoria, preco, estoque, criado_em FROM produtos
     ORDER BY id DESC LIMIT 8"
)->fetchAll();

$descricoes = [
    "produtos"  => "Cadastrar, editar e excluir produtos da loja (tela desktop).",
    "promocoes" => "Gerenciar banners e promoções do carrossel.",
    "usuarios"  => "Promover administradores e gerenciar contas.",
];

?>
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="adm.css">
    <title>RV Store - Painel ADM</title>
</head>
<body class="painel-body">
    <aside class="sidebar">
        <div class="sidebar-brand">
            <img src="../home_page/imgs_banner/logo rvPNG.png" alt="RV Store">
            <span>Administração</span>
        </div>
        <nav class="sidebar-nav">
            <a href="#resumo" class="nav-item ativo">Resumo</a>
            <a href="/RV%20STORE/home_page/home.html" class="nav-item">Ver loja</a>
            <a href="/RV%20STORE/index/php/sair.php" class="nav-item sair">Sair</a>
        </nav>
    </aside>

    <div class="painel-main">
        <header class="painel-top">
            <div>
                <p class="painel-eyebrow">Área administrativa</p>
                <h1>Painel <span class="fita">ADM</span></h1>
            </div>
            <div class="painel-user">
                <span><?= htmlspecialchars($nomeAdm) ?></span>
            </div>
        </header>

        <section id="resumo" class="stats">
            <article class="stat-card">
                <p class="stat-label">Produtos</p>
                <p class="stat-value"><?= $totalProdutos ?></p>
            </article>
            <article class="stat-card">
                <p class="stat-label">Usuários</p>
                <p class="stat-value"><?= $totalUsuarios ?></p>
            </article>
            <article class="stat-card">
                <p class="stat-label">Clientes</p>
                <p class="stat-value"><?= $totalClientes ?></p>
            </article>
            <article class="stat-card">
                <p class="stat-label">Administradores</p>
                <p class="stat-value"><?= $totalAdms ?></p>
            </article>
            <article class="stat-card">
                <p class="stat-label">Banners</p>
                <p class="stat-value"><?= $totalBanners ?></p>
            </article>
            <article class="stat-card">
                <p class="stat-label">Categorias</p>
                <p class="stat-value"><?= count($porCategoria) ?></p>
            </article>
        </section>

        <section id="atalhos" class="bloco">
            <h2>Ferramentas administrativas</h2>
            <p class="bloco-desc">Abre as telas desktop já existentes do sistema (Qt).</p>
            <div class="cards">
                <?php foreach ($TELAS as $chave => $tela): ?>
                    <div class="card">
                        <h3><?= htmlspecialchars($tela["nome"]) ?></h3>
                        <p><?= htmlspecialchars($descricoes[$chave] ?? "Abrir ferramenta administrativa.") ?></p>
                        <button type="button" class="btn-tela" data-tela="<?= htmlspecialchars($chave) ?>">
                            Abrir
                        </button>
                    </div>
                <?php endforeach; ?>
            </div>
            <p id="mensagem"></p>
        </section>

        <section id="categorias" class="bloco">
            <h2>Produtos por categoria</h2>
            <div class="tabela-wrap">
                <table class="tabela">
                    <thead>
                        <tr>
                            <th>Categoria</th>
                            <th>Quantidade</th>
                        </tr>
                    </thead>
                    <tbody>
                        <?php if (!$porCategoria): ?>
                            <tr><td colspan="2">Nenhum produto cadastrado.</td></tr>
                        <?php else: ?>
                            <?php foreach ($porCategoria as $linha): ?>
                                <tr>
                                    <td><?= htmlspecialchars($linha["categoria"]) ?></td>
                                    <td><?= (int) $linha["total"] ?></td>
                                </tr>
                            <?php endforeach; ?>
                        <?php endif; ?>
                    </tbody>
                </table>
            </div>
        </section>

        <section id="produtos-recentes" class="bloco">
            <h2>Produtos recentes</h2>
            <div class="tabela-wrap">
                <table class="tabela">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Nome</th>
                            <th>Categoria</th>
                            <th>Preço</th>
                            <th>Estoque</th>
                        </tr>
                    </thead>
                    <tbody>
                        <?php if (!$recentes): ?>
                            <tr><td colspan="5">Nenhum produto cadastrado.</td></tr>
                        <?php else: ?>
                            <?php foreach ($recentes as $p): ?>
                                <tr>
                                    <td><?= (int) $p["id"] ?></td>
                                    <td><?= htmlspecialchars($p["nome"]) ?></td>
                                    <td><?= htmlspecialchars($p["categoria"] ?? "—") ?></td>
                                    <td>R$ <?= number_format((float) $p["preco"], 2, ",", ".") ?></td>
                                    <td><?= (int) $p["estoque"] ?></td>
                                </tr>
                            <?php endforeach; ?>
                        <?php endif; ?>
                    </tbody>
                </table>
            </div>
        </section>
    </div>

    <script src="adm.js"></script>
</body>
</html>
