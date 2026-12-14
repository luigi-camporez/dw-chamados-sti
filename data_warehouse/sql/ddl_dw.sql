-- =====================================================================
-- DW Chamados STI/UFES (campus de Alegre) — esquema estrela
-- Grão da fato: 1 linha por chamado
-- DDL compatível com SQLite e MySQL 8 (executado pelo etl/load.py)
-- =====================================================================

DROP TABLE IF EXISTS fato_atendimento;
DROP TABLE IF EXISTS dim_tempo;
DROP TABLE IF EXISTS dim_categoria;
DROP TABLE IF EXISTS dim_local;
DROP TABLE IF EXISTS dim_solicitante;
DROP TABLE IF EXISTS dim_atendente;
DROP TABLE IF EXISTS dim_status;
DROP TABLE IF EXISTS etl_registro_transformacao;

CREATE TABLE dim_tempo (
    sk_tempo            INT PRIMARY KEY,          -- AAAAMMDD (-1 = não se aplica)
    data                DATE,
    ano                 INT,
    semestre            INT,
    trimestre           INT,
    mes                 INT,
    nome_mes            VARCHAR(20),
    ano_mes             VARCHAR(7),
    dia                 INT,
    dia_semana          INT,                      -- 1 = segunda
    nome_dia_semana     VARCHAR(15),
    fim_de_semana       INT,
    flag_feriado        INT,
    feriado             VARCHAR(80),
    dia_util            INT,
    periodo_academico   VARCHAR(30)               -- Letivo, Recesso/Férias, Suspensão, Ensino remoto
);

CREATE TABLE dim_categoria (
    sk_categoria        INT PRIMARY KEY,
    id_problema         INT,                      -- chave natural (problema.id)
    problema            VARCHAR(200),
    area                VARCHAR(50),
    prioridade          VARCHAR(20),
    sla_minutos         INT,
    sla_descricao       VARCHAR(20)
);

CREATE TABLE dim_local (
    sk_local            INT PRIMARY KEY,
    id_predio           INT,
    campus              VARCHAR(50),
    predio              VARCHAR(100),
    latitude            DECIMAL(10,7),    -- posição do prédio (Mapa do Campus Alegre da UFES)
    longitude           DECIMAL(10,7),
    area_campus         VARCHAR(40),      -- Sede | Área Experimental de Rive | Sem posição no mapa
    fonte_posicao       VARCHAR(200),
    mapa_x              DECIMAL(8,1),     -- posição na imagem do mapa (px, origem embaixo à esquerda)
    mapa_y              DECIMAL(8,1)
);

CREATE TABLE dim_solicitante (
    sk_solicitante      INT PRIMARY KEY,
    id_usuario          INT,
    usuario             VARCHAR(100),
    perfil_usuario      VARCHAR(20),
    id_setor            INT,
    setor               VARCHAR(120),
    centro              VARCHAR(20)               -- CCAE, CCENS, CASES
);

CREATE TABLE dim_atendente (
    sk_atendente        INT PRIMARY KEY,
    id_usuario          INT,
    tecnico             VARCHAR(100),
    perfil_sistema      VARCHAR(20),
    nivel               VARCHAR(20)               -- N1 / N2
);

CREATE TABLE dim_status (
    sk_status           INT PRIMARY KEY,
    id_status           INT,
    status              VARCHAR(60),
    situacao            VARCHAR(30),
    flag_final          INT
);

CREATE TABLE fato_atendimento (
    id_chamado                  INT PRIMARY KEY,  -- dimensão degenerada
    sk_data_abertura            INT NOT NULL,
    sk_data_1a_resposta         INT NOT NULL,
    sk_data_encerramento        INT NOT NULL,
    sk_categoria                INT NOT NULL,
    sk_local                    INT NOT NULL,
    sk_solicitante              INT NOT NULL,
    sk_atendente                INT NOT NULL,
    sk_status                   INT NOT NULL,
    dt_abertura                 DATETIME,
    dt_1a_resposta              DATETIME,
    dt_encerramento             DATETIME,
    hora_abertura               INT,
    qtd_chamados                INT,
    qtd_interacoes              INT,
    qtd_tecnicos                INT,
    tempo_1a_resposta_min       DECIMAL(14,2),
    tempo_1a_resposta_util_min  DECIMAL(14,2),    -- TMPR em horas úteis (07h-18h, seg-sex, sem feriados)
    tempo_atendimento_min       DECIMAL(14,2),
    tempo_atendimento_util_min  DECIMAL(14,2),
    sla_meta_min                INT,              -- meta original da tabela sla (tempo corrido)
    sla_meta_util_min           DECIMAL(14,2),    -- meta em minutos úteis ("N dias" = N dias úteis de 11 h)
    flag_sla_ok                 INT,              -- 0/1 solução dentro da meta (nulo se não encerrado)
    flag_sla_resposta_ok        INT,              -- 0/1 1ª resposta dentro da meta (nulo se não encerrado)
    flag_fcr                    INT,
    flag_reaberto               INT,
    flag_solucao_informada      INT,
    FOREIGN KEY (sk_data_abertura)     REFERENCES dim_tempo (sk_tempo),
    FOREIGN KEY (sk_data_1a_resposta)  REFERENCES dim_tempo (sk_tempo),
    FOREIGN KEY (sk_data_encerramento) REFERENCES dim_tempo (sk_tempo),
    FOREIGN KEY (sk_categoria)         REFERENCES dim_categoria (sk_categoria),
    FOREIGN KEY (sk_local)             REFERENCES dim_local (sk_local),
    FOREIGN KEY (sk_solicitante)       REFERENCES dim_solicitante (sk_solicitante),
    FOREIGN KEY (sk_atendente)         REFERENCES dim_atendente (sk_atendente),
    FOREIGN KEY (sk_status)            REFERENCES dim_status (sk_status)
);

CREATE TABLE etl_registro_transformacao (
    id_execucao         VARCHAR(20),
    ordem               INT,
    etapa               VARCHAR(30),
    tabela              VARCHAR(60),
    regra               VARCHAR(255),
    linhas_afetadas     INT,
    detalhe             VARCHAR(255)
);

CREATE INDEX ix_fato_abertura   ON fato_atendimento (sk_data_abertura);
CREATE INDEX ix_fato_categoria  ON fato_atendimento (sk_categoria);
CREATE INDEX ix_fato_solic      ON fato_atendimento (sk_solicitante);
CREATE INDEX ix_fato_atendente  ON fato_atendimento (sk_atendente);
