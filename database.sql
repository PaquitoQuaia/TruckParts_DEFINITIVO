-- =========================================================
-- TRUCK PARTS - BANCO DE DADOS COMPATÍVEL COM app.py
-- MySQL 8.0+
-- ATENÇÃO: este script recria as tabelas. Faça backup antes.
-- =========================================================

CREATE DATABASE IF NOT EXISTS DB_truck_prts
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE DB_truck_prts;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS FINAL_PAG;
DROP TABLE IF EXISTS ITEM_CARRINHO;
DROP TABLE IF EXISTS CARRINHO;
DROP TABLE IF EXISTS FORMA_PAG;
DROP TABLE IF EXISTS CARTAO_CRED;
DROP TABLE IF EXISTS CATALOGO;
DROP TABLE IF EXISTS SUPORTE;
DROP TABLE IF EXISTS USUARIO;
DROP TABLE IF EXISTS PRODUTO;
DROP TABLE IF EXISTS ENDERECO;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE ENDERECO (
    id_endereco INT AUTO_INCREMENT PRIMARY KEY,
    cep VARCHAR(8) NOT NULL,
    logradouro VARCHAR(100) NOT NULL,
    numero VARCHAR(10) NOT NULL,
    complemento VARCHAR(100),
    bairro VARCHAR(60) NOT NULL,
    cidade VARCHAR(60) NOT NULL,
    uf CHAR(2) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE USUARIO (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    id_endereco INT NOT NULL,
    nome VARCHAR(100) NOT NULL,
    data_nascimento DATE NOT NULL,
    cpf CHAR(11) NOT NULL UNIQUE,
    telefone VARCHAR(11) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    senha VARCHAR(255) NOT NULL,
    tipo_cadastro VARCHAR(20) NOT NULL,
    interesses VARCHAR(255),
    CONSTRAINT fk_usuario_endereco
      FOREIGN KEY (id_endereco) REFERENCES ENDERECO(id_endereco)
      ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE PRODUTO (
    id_produto INT AUTO_INCREMENT PRIMARY KEY,
    descricao_prod VARCHAR(500) NOT NULL,
    preco_prod DECIMAL(10,2) NOT NULL,
    marca_produto VARCHAR(50),
    categoria VARCHAR(50) NOT NULL,
    imagem VARCHAR(255),
    estoque INT NOT NULL DEFAULT 0,
    modelo_scania VARCHAR(50),
    CHECK (preco_prod >= 0),
    CHECK (estoque >= 0)
) ENGINE=InnoDB;

CREATE TABLE CATALOGO (
    id_catalogo INT AUTO_INCREMENT PRIMARY KEY,
    id_produto INT NOT NULL,
    secoes VARCHAR(50),
    FOREIGN KEY (id_produto) REFERENCES PRODUTO(id_produto)
      ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE CARRINHO (
    id_carrinho INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    quantidade INT NOT NULL DEFAULT 0,
    sub DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    s_carrinho VARCHAR(50) DEFAULT 'aberto',
    FOREIGN KEY (id_usuario) REFERENCES USUARIO(id_usuario)
      ON DELETE CASCADE,
    CHECK (quantidade >= 0),
    CHECK (sub >= 0)
) ENGINE=InnoDB;

CREATE TABLE ITEM_CARRINHO (
    id_carrinho INT NOT NULL,
    id_produto INT NOT NULL,
    quantidade INT NOT NULL DEFAULT 1,
    preco_unitario DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (id_carrinho, id_produto),
    FOREIGN KEY (id_carrinho) REFERENCES CARRINHO(id_carrinho)
      ON DELETE CASCADE,
    FOREIGN KEY (id_produto) REFERENCES PRODUTO(id_produto)
      ON DELETE CASCADE,
    CHECK (quantidade > 0),
    CHECK (preco_unitario >= 0)
) ENGINE=InnoDB;

CREATE TABLE SUPORTE (
    id_suporte INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    numero_wts VARCHAR(11),
    FOREIGN KEY (id_usuario) REFERENCES USUARIO(id_usuario)
      ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE CARTAO_CRED (
    id_cartao INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    titular_cartao VARCHAR(100) NOT NULL,
    final_cartao CHAR(4) NOT NULL,
    validade_cartao CHAR(5) NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES USUARIO(id_usuario)
      ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE FORMA_PAG (
    id_pag INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    tipo_pagamento VARCHAR(20) NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES USUARIO(id_usuario)
      ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE FINAL_PAG (
    id_final_pag INT AUTO_INCREMENT PRIMARY KEY,
    id_pag INT,
    id_carrinho INT,
    id_endereco INT,
    id_usuario INT NOT NULL,
    frete DECIMAL(10,2) DEFAULT 0.00,
    forma_de_envio VARCHAR(20),
    parcelas INT NOT NULL DEFAULT 1,
    FOREIGN KEY (id_pag) REFERENCES FORMA_PAG(id_pag),
    FOREIGN KEY (id_carrinho) REFERENCES CARRINHO(id_carrinho),
    FOREIGN KEY (id_endereco) REFERENCES ENDERECO(id_endereco),
    FOREIGN KEY (id_usuario) REFERENCES USUARIO(id_usuario)
      ON DELETE CASCADE
) ENGINE=InnoDB;

INSERT INTO PRODUTO (
    descricao_prod,
    preco_prod,
    marca_produto,
    categoria,
    imagem,
    estoque,
    modelo_scania
)

WITH RECURSIVE numeros AS (

    SELECT 1 AS numero

    UNION ALL

    SELECT numero + 1
    FROM numeros
    WHERE numero < 500
),

produtos_base AS (

    -- 01
    SELECT
        1 AS base_id,
        'Bomba D''Água' AS nome,
        389.90 AS preco,
        'Motor' AS categoria,
        'imagens/bomba_dagua.webp' AS imagem

    UNION ALL

    -- 02
    SELECT
        2,
        'Bomba de Óleo',
        459.90,
        'Motor',
        'imagens/bomba_oleo.webp'

    UNION ALL

    -- 03
    SELECT
        3,
        'Junta do Cabeçote',
        289.90,
        'Motor',
        'imagens/junta_cabecote.webp'

    UNION ALL

    -- 04
    SELECT
        4,
        'Bomba de Combustível',
        529.90,
        'Combustível',
        'imagens/bomba_combustivel.webp'

    UNION ALL

    -- 05
    SELECT
        5,
        'Radiador',
        1299.90,
        'Arrefecimento',
        'imagens/radiador.webp'

    UNION ALL

    -- 06
    SELECT
        6,
        'Intercooler',
        1099.90,
        'Arrefecimento',
        'imagens/intercooler.webp'

    UNION ALL

    -- 07
    SELECT
        7,
        'Ventoinha do Radiador',
        449.90,
        'Arrefecimento',
        'imagens/ventoinha.webp'

    UNION ALL

    -- 08
    SELECT
        8,
        'Reservatório de Expansão',
        259.90,
        'Arrefecimento',
        'imagens/reservatorio.webp'

    UNION ALL

    -- 09
    SELECT
        9,
        'Válvula Termostática',
        189.90,
        'Arrefecimento',
        'imagens/valvula_termostatica.webp'

    UNION ALL

    -- 10
    SELECT
        10,
        'Filtro de Óleo',
        89.90,
        'Filtros',
        'imagens/filtro_oleo.webp'

    UNION ALL

    -- 11
    SELECT
        11,
        'Filtro de Ar',
        139.90,
        'Filtros',
        'imagens/filtro_ar.webp'

    UNION ALL

    -- 12
    SELECT
        12,
        'Kit de Embreagem',
        1499.90,
        'Embreagem',
        'imagens/kit_embreagem.webp'

    UNION ALL

    -- 13
    SELECT
        13,
        'Pastilha de Freio',
        249.90,
        'Freios',
        'imagens/pastilha_freio.webp'

    UNION ALL

    -- 14
    SELECT
        14,
        'Amortecedor Dianteiro',
        649.90,
        'Suspensão',
        'imagens/amortecedor_dianteiro.webp'

    UNION ALL

    -- 15
    SELECT
        15,
        'Cruzeta do Cardan',
        289.90,
        'Transmissão',
        'imagens/cruzeta_cardan.webp'

    UNION ALL

    -- 16
    SELECT
        16,
        'Alternador',
        1099.90,
        'Elétrica',
        'imagens/alternador.webp'

    UNION ALL

    -- 17
    SELECT
        17,
        'Farol Principal',
        499.90,
        'Iluminação',
        'imagens/farol.webp'

    UNION ALL

    -- 18
    SELECT
        18,
        'Retrovisor Externo',
        349.90,
        'Cabine',
        'imagens/retrovisor.webp'

    UNION ALL

    -- 19
    SELECT
        19,
        'Maçaneta da Porta',
        129.90,
        'Cabine',
        'imagens/macaneta.webp'

    UNION ALL

    -- 20
    SELECT
        20,
        'Para-choque Dianteiro',
        1299.90,
        'Cabine',
        'imagens/parachoque.webp'

    UNION ALL

    -- 21
    SELECT
        21,
        'Bomba Hidráulica',
        739.90,
        'Hidráulica',
        'imagens/bomba_hidraulica.webp'

    UNION ALL

    -- 22
    SELECT
        22,
        'Compressor de Ar',
        899.90,
        'Motor',
        'imagens/compressor_ar.webp'

    UNION ALL

    -- 23
    SELECT
        23,
        'Disco de Freio',
        589.90,
        'Freios',
        'imagens/disco_freio.webp'

    UNION ALL

    -- 24
    SELECT
        24,
        'Mola Traseira',
        479.90,
        'Suspensão',
        'imagens/mola_traseira.webp'
),

-- =========================================
-- MODELOS SCANIA
-- =========================================

modelos AS (

    SELECT 1 AS id, 'R 450' AS modelo

    UNION ALL SELECT 2, 'R 500'

    UNION ALL SELECT 3, 'R 540'

    UNION ALL SELECT 4, 'R 620'

    UNION ALL SELECT 5, 'R 660'

    UNION ALL SELECT 6, 'R 730'

    UNION ALL SELECT 7, 'G 360'

    UNION ALL SELECT 8, 'G 410'

    UNION ALL SELECT 9, 'G 450'

    UNION ALL SELECT 10, 'G 500'

    UNION ALL SELECT 11, 'P 250'

    UNION ALL SELECT 12, 'P 280'

    UNION ALL SELECT 13, 'P 310'

    UNION ALL SELECT 14, 'P 320'

    UNION ALL SELECT 15, 'P 360'

    UNION ALL SELECT 16, 'P 410'

    UNION ALL SELECT 17, 'S 450'

    UNION ALL SELECT 18, 'S 500'

    UNION ALL SELECT 19, 'S 540'

    UNION ALL SELECT 20, 'S 730'
)

SELECT

    -- =====================================
    -- NOME + CÓDIGO
    -- =====================================

    CONCAT(
        pb.nome,
        ' ',
        LPAD(
            1000000000
            + (
                ((n.numero - 1) * 24)
                + pb.base_id
            ),
            10,
            '0'
        )
    ) AS descricao_prod,

    -- =====================================
    -- PREÇO
    -- =====================================

    ROUND(
        pb.preco
        +
        (
            (
                (n.numero * pb.base_id) % 17
            ) * 13.50
        ),
        2
    ) AS preco_prod,

    -- =====================================
    -- MARCA
    -- =====================================

    'Scania' AS marca_produto,

    -- =====================================
    -- CATEGORIA
    -- =====================================

    pb.categoria,

    -- =====================================
    -- IMAGEM
    -- =====================================

    pb.imagem,

    -- =====================================
    -- ESTOQUE
    -- =====================================

    5 + (
        (n.numero * pb.base_id) % 26
    ) AS estoque,

    -- =====================================
    -- MODELO SCANIA
    -- =====================================

    m.modelo AS modelo_scania

FROM numeros n

CROSS JOIN produtos_base pb

JOIN modelos m
    ON m.id =
       (
           (
               n.numero
               + pb.base_id
               - 2
           ) % 20
       ) + 1

WHERE
    (
        (n.numero - 1) * 24
        + pb.base_id
    ) <= 500

ORDER BY
    n.numero,
    pb.base_id;


-- =========================================

-- PREENCHER CATÁLOGO
-- =========================================

INSERT INTO CATALOGO (
    id_produto,
    secoes
)

SELECT
    id_produto,
    categoria

FROM PRODUTO;


-- =========================================

-- POPULAÇÃO DE 500 ENDEREÇOS
-- =========================================

INSERT INTO ENDERECO (
    cep,
    logradouro,
    numero,
    complemento,
    bairro,
    cidade,
    uf
)
WITH RECURSIVE numeros_usuarios AS (
    SELECT 1 AS numero
    UNION ALL
    SELECT numero + 1
    FROM numeros_usuarios
    WHERE numero < 500
)
SELECT
    LPAD(10000000 + numero, 8, '0') AS cep,
    CONCAT('Rua das Peças ', numero) AS logradouro,
    CAST(100 + numero AS CHAR) AS numero,
    CASE
        WHEN numero % 5 = 0 THEN CONCAT('Apto ', numero)
        WHEN numero % 5 = 1 THEN 'Casa'
        WHEN numero % 5 = 2 THEN 'Sala comercial'
        WHEN numero % 5 = 3 THEN 'Fundos'
        ELSE 'Bloco A'
    END AS complemento,
    'Centro' AS bairro,
    'Suzano' AS cidade,
    'SP' AS uf
FROM numeros_usuarios;


-- POPULAÇÃO DE 500 USUÁRIOS
-- SENHA DE TODOS: 123456
-- =========================================

INSERT INTO USUARIO (
    id_endereco,
    nome,
    data_nascimento,
    cpf,
    telefone,
    email,
    senha,
    tipo_cadastro,
    interesses
)
WITH RECURSIVE numeros_usuarios AS (
    SELECT 1 AS numero
    UNION ALL
    SELECT numero + 1
    FROM numeros_usuarios
    WHERE numero < 500
)
SELECT
    numero AS id_endereco,

    CONCAT(
        CASE ((numero - 1) % 20)
            WHEN 0 THEN 'Joao'
            WHEN 1 THEN 'Carlos'
            WHEN 2 THEN 'Lucas'
            WHEN 3 THEN 'Gabriel'
            WHEN 4 THEN 'Rafael'
            WHEN 5 THEN 'Bruno'
            WHEN 6 THEN 'Marcos'
            WHEN 7 THEN 'Felipe'
            WHEN 8 THEN 'Daniel'
            WHEN 9 THEN 'Pedro'
            WHEN 10 THEN 'Mateus'
            WHEN 11 THEN 'Andre'
            WHEN 12 THEN 'Eduardo'
            WHEN 13 THEN 'Gustavo'
            WHEN 14 THEN 'Rodrigo'
            WHEN 15 THEN 'Thiago'
            WHEN 16 THEN 'Vinicius'
            WHEN 17 THEN 'Diego'
            WHEN 18 THEN 'Leonardo'
            ELSE 'Henrique'
        END,
        ' ',
        CASE ((numero - 1) % 25)
            WHEN 0 THEN 'Silva'
            WHEN 1 THEN 'Santos'
            WHEN 2 THEN 'Oliveira'
            WHEN 3 THEN 'Souza'
            WHEN 4 THEN 'Costa'
            WHEN 5 THEN 'Pereira'
            WHEN 6 THEN 'Rodrigues'
            WHEN 7 THEN 'Almeida'
            WHEN 8 THEN 'Nascimento'
            WHEN 9 THEN 'Lima'
            WHEN 10 THEN 'Araujo'
            WHEN 11 THEN 'Fernandes'
            WHEN 12 THEN 'Carvalho'
            WHEN 13 THEN 'Gomes'
            WHEN 14 THEN 'Martins'
            WHEN 15 THEN 'Rocha'
            WHEN 16 THEN 'Ribeiro'
            WHEN 17 THEN 'Alves'
            WHEN 18 THEN 'Monteiro'
            WHEN 19 THEN 'Mendes'
            WHEN 20 THEN 'Barbosa'
            WHEN 21 THEN 'Freitas'
            WHEN 22 THEN 'Barros'
            WHEN 23 THEN 'Moura'
            ELSE 'Teixeira'
        END,
        ' ',
        LPAD(numero, 3, '0')
    ) AS nome,

    DATE_ADD('1980-01-01', INTERVAL ((numero * 37) % 10000) DAY) AS data_nascimento,

    LPAD(10000000000 + numero, 11, '0') AS cpf,

    CONCAT(
        '11',
        LPAD(900000000 + numero, 9, '0')
    ) AS telefone,

    CONCAT(
        'usuario',
        LPAD(numero, 3, '0'),
        '@truckparts.com.br'
    ) AS email,

    'pbkdf2:sha256:600000$truckparts2026$dac4355ea41c1fce33747d2f57a4397d0c8369c7e77b4eb7a27abc53e8afa94a'
        AS senha,

    CASE ((numero - 1) % 3)
        WHEN 0 THEN 'pessoa_fisica'
        WHEN 1 THEN 'revendedor'
        ELSE 'pessoa_juridica'
    END AS tipo_cadastro,

    CASE ((numero - 1) % 6)
        WHEN 0 THEN 'Mecânica'
        WHEN 1 THEN 'Elétrica'
        WHEN 2 THEN 'Acessórios'
        WHEN 3 THEN 'Pneus'
        WHEN 4 THEN 'Mecânica, Elétrica'
        ELSE 'Acessórios, Pneus'
    END AS interesses

FROM numeros_usuarios;


-- =========================================

-- Um cartão de demonstração por usuário (somente final e validade).
INSERT INTO CARTAO_CRED
    (id_usuario, titular_cartao, final_cartao, validade_cartao)
SELECT
    u.id_usuario,
    u.nome,
    LPAD(MOD((u.id_usuario * 137) + 4821, 10000), 4, '0'),
    CONCAT(
      LPAD(MOD(u.id_usuario - 1, 12) + 1, 2, '0'),
      '/',
      LPAD(MOD(u.id_usuario, 5) + 27, 2, '0')
    )
FROM USUARIO u;


CREATE OR REPLACE VIEW vw_usuarios_cartao AS
SELECT
    u.id_usuario,
    u.nome,
    u.email,
    c.id_cartao,
    c.titular_cartao,
    CONCAT('**** **** **** ', c.final_cartao) AS cartao_mascarado,
    c.validade_cartao
FROM USUARIO u
INNER JOIN CARTAO_CRED c ON c.id_usuario = u.id_usuario;

-- Consultas rápidas de conferência
SELECT COUNT(*) AS total_produtos FROM PRODUTO;
SELECT COUNT(*) AS total_usuarios FROM USUARIO;
SELECT COUNT(*) AS total_cartoes FROM CARTAO_CRED;
