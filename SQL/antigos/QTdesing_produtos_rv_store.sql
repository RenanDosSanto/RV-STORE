-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Tempo de geração: 03/11/2026 às 15:05
-- Versão do servidor: 10.4.32-MariaDB
-- Versão do PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Banco de dados: `rv_store`
--

-- --------------------------------------------------------

--
-- Estrutura para tabela `produtos`
--

CREATE TABLE `produtos` (
  `id` int(11) NOT NULL,
  `nome` varchar(150) NOT NULL,
  `preco` decimal(10,2) NOT NULL,
  `categoria` varchar(100) DEFAULT NULL,
  `estoque` int(11) NOT NULL DEFAULT 0,
  `tamanhos` varchar(50) DEFAULT NULL,
  `descricao` text DEFAULT NULL,
  `imagem1` varchar(255) DEFAULT NULL,
  `imagem2` varchar(255) DEFAULT NULL,
  `imagem3` varchar(255) DEFAULT NULL,
  `imagem4` varchar(255) DEFAULT NULL,
  `imagem5` varchar(255) DEFAULT NULL,
  `criado_em` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `produtos`
--

INSERT INTO `produtos` (`id`, `nome`, `preco`, `categoria`, `estoque`, `descricao`, `imagem1`, `imagem2`, `imagem3`, `imagem4`, `imagem5`, `criado_em`) VALUES
(2, 'tenis', 213.00, 'Calçados', 30, 'asdasd', 'D:/ETEC-2026/Back/CURSO/DS M2/BETAO - WEB 2/RV STORE/QTdesing/imagens/tenis1.jpg', NULL, NULL, NULL, NULL, '2026-11-02 21:52:24'),
(3, 'tenis preto', 999.00, 'Calçados', 3, 'asdasd', 'D:/ETEC-2026/Back/CURSO/DS M2/BETAO - WEB 2/RV STORE/QTdesing/imagens/tenis1.jpg', NULL, NULL, NULL, NULL, '2026-11-02 21:55:30'),
(4, 'Tenis Casual Preto', 150.00, 'Calçados', 80, 'Tenis casual Preto perfeito para qualquer ocasiao', 'D:/ETEC-2026/Back/CURSO/DS M2/BETAO - WEB 2/RV STORE/QTdesing/imagens/tenis1.jpg', 'D:/ETEC-2026/Back/CURSO/DS M2/BETAO - WEB 2/RV STORE/QTdesing/imagens/tenis2.jpg', 'D:/ETEC-2026/Back/CURSO/DS M2/BETAO - WEB 2/RV STORE/QTdesing/imagens/tenis3.jpg', 'D:/ETEC-2026/Back/CURSO/DS M2/BETAO - WEB 2/RV STORE/QTdesing/imagens/tenis4.jpg', 'D:/ETEC-2026/Back/CURSO/DS M2/BETAO - WEB 2/RV STORE/QTdesing/imagens/tenis5.jpg', '2026-11-02 22:05:09');

--
-- Índices para tabelas despejadas
--

--
-- Índices de tabela `produtos`
--
ALTER TABLE `produtos`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT para tabelas despejadas
--

--
-- AUTO_INCREMENT de tabela `produtos`
--
ALTER TABLE `produtos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

-- Migração para bancos já existentes (MariaDB 10.4+).
ALTER TABLE `produtos` ADD COLUMN IF NOT EXISTS `tamanhos` varchar(50) DEFAULT NULL;

-- Novo valor com desconto (opcional). Vazio/NULL = sem desconto.
ALTER TABLE `produtos` ADD COLUMN IF NOT EXISTS `desconto` decimal(10,2) DEFAULT NULL AFTER `preco`;
