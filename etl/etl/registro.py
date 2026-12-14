"""
Log da execução e registro das transformações do ETL.

Cada transformação relevante é registrada com: etapa, tabela, regra aplicada
e quantidade de linhas afetadas. Ao final, o registro vira um relatório
Markdown em etl/logs/ e uma tabela (etl_registro_transformacao) no DW.
"""
import logging
from datetime import datetime

import pandas as pd

import config

_registros = []
_execucao = datetime.now().strftime("%Y%m%d_%H%M%S")


def id_execucao() -> str:
    return _execucao


def configurar_log() -> logging.Logger:
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("etl")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s", "%Y-%m-%d %H:%M:%S")
    arq = logging.FileHandler(config.LOG_DIR / f"etl_{_execucao}.log", encoding="utf-8")
    arq.setFormatter(fmt)
    tela = logging.StreamHandler()
    tela.setFormatter(fmt)
    logger.addHandler(arq)
    logger.addHandler(tela)
    return logger


def registrar(etapa: str, tabela: str, regra: str, linhas_afetadas: int, detalhe: str = ""):
    _registros.append({
        "id_execucao": _execucao,
        "ordem": len(_registros) + 1,
        "etapa": etapa,
        "tabela": tabela,
        "regra": regra,
        "linhas_afetadas": int(linhas_afetadas),
        "detalhe": detalhe,
    })
    logging.getLogger("etl").info(f"[{etapa}] {tabela}: {regra} -> {linhas_afetadas} linha(s)")


def como_dataframe() -> pd.DataFrame:
    return pd.DataFrame(_registros)


def salvar_relatorio():
    df = como_dataframe()
    caminho = config.LOG_DIR / f"transformacoes_{_execucao}.md"
    linhas = [f"# Registro de transformações — execução {_execucao}", "",
              "| # | Etapa | Tabela | Regra aplicada | Linhas afetadas | Detalhe |",
              "|---|---|---|---|---:|---|"]
    for r in df.itertuples():
        linhas.append(f"| {r.ordem} | {r.etapa} | {r.tabela} | {r.regra} | "
                      f"{r.linhas_afetadas:,} | {r.detalhe} |".replace(",", "."))
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return caminho
