"""
CARGA — recria o esquema estrela (sql/ddl_dw.sql) e carrega dimensões,
fato, staging e o registro de transformações. Carga completa (full reload):
cada execução apaga e recarrega tudo, então o processo é reexecutável.
Também exporta CSVs do modelo em data_warehouse/export/ (alternativa para o Power BI).
"""
import logging

import pandas as pd
from sqlalchemy import create_engine, text

import config
from etl import registro

log = logging.getLogger("etl")
C = "3-Carga"
ORDEM_DIMS = ["dim_tempo", "dim_categoria", "dim_local", "dim_solicitante", "dim_atendente", "dim_status"]


def _executar_ddl(engine):
    ddl = (config.SQL_DIR / "ddl_dw.sql").read_text(encoding="utf-8")
    comandos = [c.strip() for c in ddl.split(";")]
    comandos = ["\n".join(l for l in c.splitlines() if not l.strip().startswith("--")).strip()
                for c in comandos]
    with engine.begin() as con:
        if engine.dialect.name == "mysql":
            con.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for cmd in filter(None, comandos):
            con.execute(text(cmd))
        if engine.dialect.name == "mysql":
            con.execute(text("SET FOREIGN_KEY_CHECKS = 1"))


def carregar(dfs_raw: dict, dims: dict, fato: pd.DataFrame, url: str = None):
    url = url or config.DW_URL
    if url.startswith("sqlite"):
        config.DW_DIR.mkdir(parents=True, exist_ok=True)
    engine = create_engine(url)
    log.info(f"Destino do DW: {engine.url.render_as_string(hide_password=True)}")

    # staging: cópia fiel das tabelas de origem (o "antes")
    for t, df in dfs_raw.items():
        df.to_sql(f"stg_{t}", engine, if_exists="replace", index=False, chunksize=2000)
    registro.registrar(C, "stg_*", "Staging recarregado (cópia das 9 tabelas de origem)",
                       sum(len(df) for df in dfs_raw.values()))

    _executar_ddl(engine)
    for nome in ORDEM_DIMS:
        dims[nome].to_sql(nome, engine, if_exists="append", index=False, chunksize=2000)
        registro.registrar(C, nome, "Carga da dimensão", len(dims[nome]))
    fato.to_sql("fato_atendimento", engine, if_exists="append", index=False, chunksize=2000)
    registro.registrar(C, "fato_atendimento", "Carga da tabela fato", len(fato))

    # exportação para o BI
    config.EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    for nome, df in list(dims.items()) + [("fato_atendimento", fato)]:
        df.to_csv(config.EXPORT_DIR / f"{nome}.csv", index=False, encoding="utf-8-sig", sep=";",
                  decimal=",")
    return engine


def salvar_registro(engine):
    df = registro.como_dataframe()
    df.to_sql("etl_registro_transformacao", engine, if_exists="append", index=False)
