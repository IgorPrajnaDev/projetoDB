-- Tabela de Produtos
CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    descricao TEXT,
    preco REAL NOT NULL CHECK(preco > 0),
    quantidade_estoque INTEGER NOT NULL DEFAULT 0 CHECK(quantidade_estoque >= 0),
    categoria TEXT,
    fabricado_em_mari BOOLEAN DEFAULT 0,
    data_validade TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Clientes
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cpf TEXT UNIQUE,
    email TEXT,
    telefone TEXT,
    torce_flamengo BOOLEAN DEFAULT 0,
    assiste_one_piece BOOLEAN DEFAULT 0,
    e_de_sousa BOOLEAN DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Vendedores
CREATE TABLE IF NOT EXISTS vendedores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cpf TEXT UNIQUE,
    email TEXT,
    telefone TEXT,
    senha TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Vendas
CREATE TABLE IF NOT EXISTS vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    vendedor_id INTEGER NOT NULL,
    data_venda TEXT DEFAULT CURRENT_TIMESTAMP,
    forma_pagamento TEXT NOT NULL CHECK(forma_pagamento IN ('dinheiro','cartao','boleto','pix','berries')),
    status_pagamento TEXT DEFAULT 'pendente',
    desconto REAL DEFAULT 0,
    total REAL NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(cliente_id) REFERENCES clientes(id),
    FOREIGN KEY(vendedor_id) REFERENCES vendedores(id)
);

-- Tabela de Itens de Venda
CREATE TABLE IF NOT EXISTS itens_venda (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    venda_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    preco_unitario REAL NOT NULL,
    FOREIGN KEY(venda_id) REFERENCES vendas(id),
    FOREIGN KEY(produto_id) REFERENCES produtos(id)
);

-- Índices
CREATE INDEX IF NOT EXISTS idx_produtos_nome ON produtos(nome);
CREATE INDEX IF NOT EXISTS idx_produtos_categoria ON produtos(categoria);
CREATE INDEX IF NOT EXISTS idx_clientes_nome ON clientes(nome);
CREATE INDEX IF NOT EXISTS idx_clientes_cpf ON clientes(cpf);
CREATE INDEX IF NOT EXISTS idx_vendas_data ON vendas(data_venda);
CREATE INDEX IF NOT EXISTS idx_vendas_vendedor ON vendas(vendedor_id);

-- View: Relatório de Vendas Mensais
CREATE VIEW IF NOT EXISTS v_relatorio_vendas_mensais AS
SELECT
    v.vendedor_id,
    ve.nome AS vendedor_nome,
    strftime('%Y-%m', v.data_venda) AS mes,
    COUNT(v.id) AS total_vendas,
    SUM(v.total) AS total_faturado
FROM vendas v
JOIN vendedores ve ON ve.id = v.vendedor_id
WHERE v.status_pagamento != 'cancelada'
GROUP BY v.vendedor_id, strftime('%Y-%m', v.data_venda);

-- View: Produtos com Estoque Baixo
CREATE VIEW IF NOT EXISTS v_produtos_estoque_baixo AS
SELECT * FROM produtos WHERE quantidade_estoque < 5;

-- Trigger: Atualiza Estoque após inserção de item de venda
CREATE TRIGGER IF NOT EXISTS trg_atualiza_estoque
AFTER INSERT ON itens_venda
BEGIN
    UPDATE produtos
    SET quantidade_estoque = quantidade_estoque - NEW.quantidade
    WHERE id = NEW.produto_id;
END;

-- Dados de Exemplo: Produtos
INSERT OR IGNORE INTO produtos (id, nome, descricao, preco, quantidade_estoque, categoria, fabricado_em_mari, data_validade) VALUES
(1, 'Dipirona 500mg', 'Analgésico e antitérmico', 4.90, 100, 'Analgésico', 0, '2026-12-31'),
(2, 'Amoxicilina 500mg', 'Antibiótico de amplo espectro', 18.50, 60, 'Antibiótico', 0, '2025-11-30'),
(3, 'Vitamina C 1g', 'Suplemento vitamínico', 12.00, 200, 'Suplemento', 1, '2027-06-30'),
(4, 'Ibuprofeno 400mg', 'Anti-inflamatório e analgésico', 9.80, 80, 'Anti-inflamatório', 0, '2026-08-15'),
(5, 'Soro Fisiológico 250ml', 'Solução isotônica para uso externo', 3.50, 3, 'Solução', 1, '2025-09-30');

-- Dados de Exemplo: Clientes
INSERT OR IGNORE INTO clientes (id, nome, cpf, email, telefone, torce_flamengo, assiste_one_piece, e_de_sousa) VALUES
(1, 'João Silva', '111.222.333-44', 'joao@email.com', '(83) 99001-1234', 1, 0, 0),
(2, 'Maria Oliveira', '222.333.444-55', 'maria@email.com', '(83) 98002-5678', 0, 1, 0),
(3, 'Pedro Santos', '333.444.555-66', 'pedro@email.com', '(83) 97003-9012', 0, 0, 1);

-- Dados de Exemplo: Vendedores
-- Nota: senhas de exemplo em texto simples apenas para seed inicial.
-- A aplicação usa hash ao cadastrar via formulário.
INSERT OR IGNORE INTO vendedores (id, nome, cpf, email, telefone, senha) VALUES
(1, 'Ana Costa', '444.555.666-77', 'ana@farmacia.com', '(83) 96004-3456', 'senha123'),
(2, 'Carlos Lima', '555.666.777-88', 'carlos@farmacia.com', '(83) 95005-7890', 'senha123');
