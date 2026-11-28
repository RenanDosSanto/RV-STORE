CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nome TEXT NOT NULL,
  login TEXT NOT NULL UNIQUE COLLATE NOCASE,
  senha TEXT NOT NULL,
  tipo TEXT NOT NULL DEFAULT 'cliente',
  criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS produtos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nome TEXT NOT NULL,
  preco REAL NOT NULL,
  desconto REAL DEFAULT NULL,
  categoria TEXT DEFAULT NULL,
  estoque INTEGER NOT NULL DEFAULT 0,
  tamanhos TEXT DEFAULT NULL,
  descricao TEXT DEFAULT NULL,
  imagem1 TEXT DEFAULT NULL,
  imagem2 TEXT DEFAULT NULL,
  imagem3 TEXT DEFAULT NULL,
  imagem4 TEXT DEFAULT NULL,
  imagem5 TEXT DEFAULT NULL,
  criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS imagens (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nome TEXT NOT NULL,
  arquivo TEXT NOT NULL,
  criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS banners (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  imagem_id INTEGER NOT NULL,
  titulo TEXT NOT NULL,
  link TEXT NULL,
  ordem INTEGER NOT NULL DEFAULT 0,
  ativo INTEGER NOT NULL DEFAULT 1,
  data_inicio TEXT NOT NULL,
  data_fim TEXT NULL,
  FOREIGN KEY (imagem_id) REFERENCES imagens(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS carrinho (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_id INTEGER NOT NULL,
  produto_id INTEGER NOT NULL,
  tamanho TEXT DEFAULT NULL,
  quantidade INTEGER NOT NULL DEFAULT 1,
  criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
  UNIQUE(usuario_id, produto_id, tamanho),
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
  FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE
);
