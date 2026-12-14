"""
Orquestrador do ETL — DW Chamados STI/UFES (campus de Alegre)

Uso:
    python run_etl.py                         # fonte = dump .sql, DW = SQLite
    python run_etl.py --fonte mysql           # lê do MySQL transacional (config.MYSQL_FONTE_URL)
    python run_etl.py --dw-url "mysql+pymysql://user:senha@localhost/dw_chamados"

Fluxo: Extração -> Staging -> Transformação -> Carga -> Validação -> Evidências
Cada execução recria o DW do zero (full reload), então pode ser repetida.
"""
import argparse
import sys
import time

import config
from etl import evidencias, extract, fontes_externas, load, registro, transform, validate


def main():
    ap = argparse.ArgumentParser(description="ETL do DW de chamados STI/UFES")
    ap.add_argument("--fonte", choices=["dump", "mysql"], default=config.FONTE)
    ap.add_argument("--dw-url", default=config.DW_URL, help="URL SQLAlchemy do Data Warehouse")
    args = ap.parse_args()

    log = registro.configurar_log()
    inicio = time.time()
    log.info("=" * 70)
    log.info(f"Início do ETL — execução {registro.id_execucao()}")

    # 1. Extração
    raw = extract.extrair(args.fonte)
    feriados = fontes_externas.feriados(int(config.CALENDARIO_INICIO[:4]), int(config.CALENDARIO_FIM[:4]))
    calendario = fontes_externas.calendario_academico()
    predios = fontes_externas.predios_campus()

    # 2. Transformação
    limpo, dims, fato = transform.transformar(raw, feriados, calendario, predios)

    # 3. Carga
    engine = load.carregar(raw, dims, fato, args.dw_url)

    # 4. Validação
    auditoria = limpo["ocorrencia"]["descricao"].str.lower().str.match(transform.RE_AUDITORIA)
    esperado = {"removidos": limpo["_removidos"],          # {motivo: ids} decididos na transformação
                "interacoes": int((~auditoria).sum())}
    ok = validate.validar(engine, esperado)

    # 5. Registro e evidências
    load.salvar_registro(engine)
    rel = registro.salvar_relatorio()
    ev, *_ = evidencias.gerar(engine, raw, limpo, fato)
    log.info(f"Registro de transformações: {rel}")
    log.info(f"Exemplos antes/depois: {ev}")
    log.info(f"Fim do ETL em {time.time() - inicio:.1f}s — validação {'APROVADA' if ok else 'COM FALHAS'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
