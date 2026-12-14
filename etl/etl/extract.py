"""
EXTRAÇÃO — lê as 9 tabelas do sistema de chamados (helpdesk) e grava uma
cópia fiel em data_warehouse/staging/raw/ (CSV). Nada é alterado aqui: essa cópia é o
"antes" usado na comparação com os dados transformados.

Duas fontes possíveis (config.FONTE):
  * "dump"  -> arquivo .sql do mysqldump, lido pelo etl/dump_parser.py
  * "mysql" -> servidor MySQL com o banco helpdesk carregado
"""
import logging

import pandas as pd
from sqlalchemy import create_engine, text

import config
from etl import registro
from etl.dump_parser import ler_dump

TABELAS = ["area", "chamado", "ocorrencia", "predio", "problema",
           "setor", "sla", "status", "usuario"]

log = logging.getLogger("etl")


def _do_dump(caminho) -> dict:
    log.info(f"Lendo dump: {caminho}")
    bruto = ler_dump(str(caminho))
    return {t: pd.DataFrame(bruto[t]["linhas"], columns=bruto[t]["colunas"]) for t in TABELAS}


def _do_mysql(url) -> dict:
    log.info("Lendo do MySQL (banco transacional)")
    engine = create_engine(url)
    dfs = {}
    with engine.connect() as con:
        # mesmo fuso do mysqldump: TIMESTAMPs devolvidos em UTC
        con.execute(text("SET time_zone = '+00:00'"))
        for t in TABELAS:
            dfs[t] = pd.read_sql(text(f"SELECT * FROM `{t}`"), con)
    return dfs


def _padronizar_tipos(dfs: dict) -> dict:
    """Deixa as duas fontes com os mesmos tipos (texto, data e hora como string)."""
    for t, df in dfs.items():
        for col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")
            elif pd.api.types.is_timedelta64_dtype(df[col]):
                s = df[col].dt.components
                df[col] = (s.hours.astype(str).str.zfill(2) + ":" + s.minutes.astype(str).str.zfill(2)
                           + ":" + s.seconds.astype(str).str.zfill(2))
    return dfs


def extrair(fonte: str = None) -> dict:
    fonte = fonte or config.FONTE
    if fonte == "dump":
        dfs = _do_dump(config.DUMP_PATH)
    elif fonte == "mysql":
        dfs = _do_mysql(config.MYSQL_FONTE_URL)
    else:
        raise ValueError(f"Fonte desconhecida: {fonte}")
    dfs = _padronizar_tipos(dfs)

    destino = config.STAGING_DIR / "raw"
    destino.mkdir(parents=True, exist_ok=True)
    for t, df in dfs.items():
        df.to_csv(destino / f"{t}.csv", index=False, encoding="utf-8")
        registro.registrar("1-Extração", t, f"Extraída da fonte '{fonte}'", len(df),
                           f"{len(df.columns)} colunas")
    return dfs
