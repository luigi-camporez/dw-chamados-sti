"""
Configurações do ETL — edite aqui (ou use variáveis de ambiente / argumentos
do run_etl.py) para apontar para outra fonte ou outro banco de destino.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent          # pasta etl/
REPO_DIR = BASE_DIR.parent                           # raiz do repositório

# ---------------------------------------------------------------- Pastas
RAW_DIR = REPO_DIR / "dados" / "brutos"
SEEDS_DIR = REPO_DIR / "dados" / "complementares"
STAGING_DIR = REPO_DIR / "data_warehouse" / "staging"
DW_DIR = REPO_DIR / "data_warehouse"
EXPORT_DIR = REPO_DIR / "data_warehouse" / "export"
SQL_DIR = REPO_DIR / "data_warehouse" / "sql"
LOG_DIR = BASE_DIR / "logs"
DOCS_DIR = REPO_DIR / "documentacao"

# ---------------------------------------------------------------- Fonte
# "dump"  -> lê direto o arquivo .sql exportado do sistema (não precisa de MySQL)
# "mysql" -> lê do banco transacional helpdesk em um servidor MySQL
FONTE = os.getenv("ETL_FONTE", "dump")
DUMP_PATH = Path(os.getenv("ETL_DUMP", RAW_DIR / "dump-helpdesk-202609181736.sql"))
MYSQL_FONTE_URL = os.getenv(
    "ETL_MYSQL_FONTE", "mysql+pymysql://root:senha@localhost:3306/helpdesk?charset=utf8mb4")

# ---------------------------------------------------------------- Destino (DW)
# Padrão: SQLite (um arquivo, roda em qualquer máquina).
# Para MySQL: mysql+pymysql://usuario:senha@localhost:3306/dw_chamados?charset=utf8mb4
DW_URL = os.getenv("ETL_DW_URL", f"sqlite:///{(DW_DIR / 'dw_chamados.db').as_posix()}")

# ---------------------------------------------------------------- Regras de negócio
# Os TIMESTAMP do MySQL saem do mysqldump em UTC (SET TIME_ZONE='+00:00').
FUSO_ORIGEM = "UTC"
FUSO_LOCAL = "America/Sao_Paulo"

# Expediente usado para o tempo útil (SLA em horas úteis)
EXPEDIENTE_INICIO = 7   # 07:00
EXPEDIENTE_FIM = 18     # 18:00

# Base do flag_sla_ok: "util" (só expediente em dias úteis) ou "corrido"
#   util    -> tempo em minutos úteis comparado à meta convertida para minutos úteis
#              (metas >= 24 h: "N dias" = N dias úteis de expediente; metas < 24 h: horas de expediente)
#   corrido -> tempo de relógio comparado à meta original da tabela sla
SLA_BASE = os.getenv("ETL_SLA_BASE", "util")
MINUTOS_DIA_UTIL = (EXPEDIENTE_FIM - EXPEDIENTE_INICIO) * 60   # 660 min (11 h)

# Período do calendário (dim_tempo)
CALENDARIO_INICIO = "2017-01-01"
CALENDARIO_FIM = "2026-12-31"

# Status finais (operadorOcorrer = 0 na tabela status)
STATUS_ENCERRADO = 3
STATUS_CANCELADO = 4
STATUS_NAO_SOLUCIONADO = 9

# Janela para considerar um chamado cancelado como duplicado de outro
JANELA_DUPLICIDADE_HORAS = 24
