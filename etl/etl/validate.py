"""
VALIDAÇÃO — consultas SQL no DW carregado para conferir a carga:
reconciliação de contagens, chaves, integridade referencial, domínios das
flags, coerência das datas e um resumo dos KPIs. Gera etl/logs/validacao_*.md.
"""
import logging

import pandas as pd
from sqlalchemy import text

import config
from etl import registro

log = logging.getLogger("etl")

DIMS = [("sk_data_abertura", "dim_tempo", "sk_tempo"),
        ("sk_data_1a_resposta", "dim_tempo", "sk_tempo"),
        ("sk_data_encerramento", "dim_tempo", "sk_tempo"),
        ("sk_categoria", "dim_categoria", "sk_categoria"),
        ("sk_local", "dim_local", "sk_local"),
        ("sk_solicitante", "dim_solicitante", "sk_solicitante"),
        ("sk_atendente", "dim_atendente", "sk_atendente"),
        ("sk_status", "dim_status", "sk_status")]

# TMA e TMPR na MESMA base (só chamados encerrados), em tempo corrido e em horas úteis.
SQL_KPIS = """
SELECT
  COUNT(*)                                                     AS volume_chamados,
  SUM(CASE WHEN s.situacao = 'Encerrado' THEN 1 ELSE 0 END)    AS encerrados,
  ROUND(AVG(CASE WHEN s.situacao = 'Encerrado' THEN f.tempo_atendimento_min END) / 60, 1)       AS tma_horas,
  ROUND(AVG(CASE WHEN s.situacao = 'Encerrado' THEN f.tempo_atendimento_util_min END) / 60, 1)  AS tma_util_horas,
  ROUND(AVG(CASE WHEN s.situacao = 'Encerrado' THEN f.tempo_1a_resposta_min END) / 60, 1)       AS tmpr_horas,
  ROUND(AVG(CASE WHEN s.situacao = 'Encerrado' THEN f.tempo_1a_resposta_util_min END) / 60, 1)  AS tmpr_util_horas,
  ROUND(100.0 * AVG(f.flag_sla_ok), 1)                         AS pct_sla_solucao,
  ROUND(100.0 * AVG(f.flag_sla_resposta_ok), 1)                AS pct_sla_resposta,
  ROUND(100.0 * AVG(f.flag_fcr), 1)                            AS pct_fcr,
  ROUND(100.0 * AVG(f.flag_reaberto), 1)                       AS pct_reabertura
FROM fato_atendimento f
JOIN dim_status s ON s.sk_status = f.sk_status
"""

# Tempos individuais dos encerrados, para as medianas (SQLite não tem MEDIAN)
SQL_TEMPOS = """
SELECT t.ano, f.tempo_atendimento_util_min, f.tempo_1a_resposta_min, f.tempo_1a_resposta_util_min
FROM fato_atendimento f
JOIN dim_status s ON s.sk_status = f.sk_status
JOIN dim_tempo t ON t.sk_tempo = f.sk_data_abertura
WHERE s.situacao = 'Encerrado'
"""

SQL_ANO = """
SELECT t.ano, COUNT(*) AS chamados,
       ROUND(100.0 * AVG(f.flag_sla_ok), 1) AS pct_sla_solucao,
       ROUND(100.0 * AVG(f.flag_sla_resposta_ok), 1) AS pct_sla_resposta,
       ROUND(100.0 * AVG(f.flag_reaberto), 1) AS pct_reabertura,
       ROUND(AVG(CASE WHEN s.situacao = 'Encerrado' THEN f.tempo_1a_resposta_min END) / 60, 1) AS tmpr_media_h
FROM fato_atendimento f
JOIN dim_tempo t ON t.sk_tempo = f.sk_data_abertura
JOIN dim_status s ON s.sk_status = f.sk_status
GROUP BY t.ano ORDER BY t.ano
"""


def _q(con, sql):
    return pd.read_sql(text(sql), con)


def validar(engine, esperado: dict) -> bool:
    checks = []

    def check(nome, ok, obtido, esperado_txt=""):
        checks.append((nome, "OK" if ok else "FALHOU", obtido, esperado_txt))
        (log.info if ok else log.error)(f"[validação] {nome}: {'OK' if ok else 'FALHOU'} ({obtido})")

    with engine.connect() as con:
        # Reconciliação staging x fato pelos IDs (não pela diferença de contagens, que
        # seria circular): o que sumiu da fato tem de ser exatamente o que a
        # transformação declarou remover, e nada pode aparecer na fato sem estar na origem.
        ids_stg = set(_q(con, "SELECT id FROM stg_chamado")["id"].astype(int))
        ids_fato = set(_q(con, "SELECT id_chamado FROM fato_atendimento")["id_chamado"].astype(int))
        rem = esperado["removidos"]
        declarados = set().union(*rem.values())
        detalhe = " + ".join(f"{len(v)} {k}" for k, v in rem.items())
        check("Chamados: staging − removidos declarados = fato",
              len(ids_stg) - len(declarados) == len(ids_fato),
              f"{len(ids_stg)} − ({detalhe}) = {len(ids_fato)}")
        check("IDs ausentes na fato = exatamente os removidos declarados",
              ids_stg - ids_fato == declarados, f"{len(ids_stg - ids_fato)} ausentes / {len(declarados)} declarados")
        check("Nenhum chamado na fato sem origem no staging", not (ids_fato - ids_stg),
              f"{len(ids_fato - ids_stg)}")
        n_fato = len(ids_fato)

        n_pk = _q(con, "SELECT COUNT(DISTINCT id_chamado) n FROM fato_atendimento")["n"][0]
        check("Fato sem chamado duplicado (grão = 1 chamado)", n_pk == n_fato, f"{n_pk} distintos")

        inter = _q(con, "SELECT SUM(qtd_interacoes) n FROM fato_atendimento")["n"][0]
        check("Interações na fato = ocorrências tratadas (sem auditoria)",
              int(inter) == esperado["interacoes"], f"{int(inter)} / {esperado['interacoes']}")

        for fk, dim, pk in DIMS:
            orf = _q(con, f"SELECT COUNT(*) n FROM fato_atendimento f LEFT JOIN {dim} d "
                          f"ON d.{pk} = f.{fk} WHERE d.{pk} IS NULL")["n"][0]
            check(f"Integridade {fk} -> {dim}", orf == 0, f"{orf} órfãos")

        for dim in ["dim_categoria", "dim_local", "dim_solicitante", "dim_atendente", "dim_status"]:
            pk = "sk_" + dim.split("_", 1)[1]
            n = _q(con, f"SELECT COUNT(*) n FROM {dim} WHERE {pk} = -1")["n"][0]
            check(f"{dim} tem membro 'desconhecido' (-1)", n == 1, f"{n}")

        for flag in ["flag_sla_ok", "flag_sla_resposta_ok", "flag_fcr", "flag_reaberto",
                     "flag_solucao_informada"]:
            n = _q(con, f"SELECT COUNT(*) n FROM fato_atendimento WHERE {flag} NOT IN (0,1)")["n"][0]
            check(f"Domínio de {flag} em {{0,1,nulo}}", n == 0, f"{n} fora do domínio")

        neg = _q(con, "SELECT COUNT(*) n FROM fato_atendimento WHERE tempo_1a_resposta_min < 0 "
                      "OR tempo_1a_resposta_util_min < 0 "
                      "OR tempo_atendimento_min < 0 OR tempo_atendimento_util_min < 0")["n"][0]
        check("Tempos não negativos", neg == 0, f"{neg}")

        enc = "f.sk_status IN (SELECT sk_status FROM dim_status WHERE situacao = 'Encerrado')"
        n = _q(con, f"SELECT COUNT(*) n FROM fato_atendimento f WHERE {enc} AND sk_data_encerramento = -1")["n"][0]
        check("Todo chamado encerrado tem data de encerramento", n == 0, f"{n} sem data")

        n = _q(con, f"SELECT COUNT(*) n FROM fato_atendimento f WHERE NOT ({enc}) AND "
                    "(flag_sla_ok IS NOT NULL OR flag_sla_resposta_ok IS NOT NULL "
                    "OR flag_fcr IS NOT NULL OR flag_reaberto IS NOT NULL)")["n"][0]
        check("Flags de KPI nulas fora dos encerrados", n == 0, f"{n} preenchidas indevidamente")

        n = _q(con, f"SELECT COUNT(*) n FROM fato_atendimento f WHERE {enc} AND "
                    "(flag_fcr IS NULL OR flag_reaberto IS NULL)")["n"][0]
        check("Flags de KPI preenchidas em todo encerrado", n == 0, f"{n} nulas")

        n = _q(con, "SELECT COUNT(*) n FROM fato_atendimento WHERE flag_reaberto = 1 AND flag_fcr = 1")["n"][0]
        check("Reaberto nunca conta como FCR", n == 0, f"{n}")

        n = _q(con, "SELECT COUNT(*) n FROM fato_atendimento "
                    "WHERE tempo_1a_resposta_util_min > tempo_1a_resposta_min + 0.01")["n"][0]
        check("TMPR útil <= TMPR corrido", n == 0, f"{n}")

        n = _q(con, "SELECT COUNT(*) n FROM fato_atendimento WHERE sla_meta_util_min > sla_meta_min + 0.01")["n"][0]
        check("Meta em minutos úteis <= meta original", n == 0, f"{n}")

        incoer = _q(con, "SELECT COUNT(*) n FROM fato_atendimento f JOIN dim_status s ON s.sk_status=f.sk_status "
                         "WHERE s.flag_final = 0 AND f.sk_data_encerramento <> -1")["n"][0]
        check("Chamados em aberto sem data de encerramento", incoer == 0, f"{incoer}")

        util = _q(con, "SELECT COUNT(*) n FROM fato_atendimento "
                       "WHERE tempo_atendimento_util_min > tempo_atendimento_min + 0.01")["n"][0]
        check("Tempo útil <= tempo corrido", util == 0, f"{util}")

        sem_tempo = _q(con, "SELECT COUNT(*) n FROM fato_atendimento WHERE sk_data_abertura = -1")["n"][0]
        check("Toda abertura cai no calendário (dim_tempo)", sem_tempo == 0, f"{sem_tempo}")

        from etl import mapa_campus as mc
        fora = _q(con, f"SELECT COUNT(*) n FROM dim_local WHERE mapa_x IS NOT NULL AND "
                       f"(mapa_x < 0 OR mapa_x > {mc.LARGURA} OR mapa_y < 0 OR mapa_y > {mc.ALTURA})")["n"][0]
        check("Posição dos prédios dentro da imagem do mapa", fora == 0, f"{fora} fora")
        incoer = _q(con, "SELECT COUNT(*) n FROM dim_local WHERE "
                         "(area_campus = 'Sem posição no mapa' AND mapa_x IS NOT NULL) OR "
                         "(area_campus <> 'Sem posição no mapa' AND mapa_x IS NULL)")["n"][0]
        check("Área do campus coerente com a posição no mapa", incoer == 0, f"{incoer} incoerentes")

        kpis = _q(con, SQL_KPIS)
        por_ano = _q(con, SQL_ANO)
        tempos = _q(con, SQL_TEMPOS)

    for c in ["tempo_atendimento_util_min", "tempo_1a_resposta_min", "tempo_1a_resposta_util_min"]:
        tempos[c] = pd.to_numeric(tempos[c], errors="coerce")
    medianas = pd.DataFrame([{
        "tma_util_mediana_h": round(tempos["tempo_atendimento_util_min"].median() / 60, 1),
        "tmpr_mediana_min": round(tempos["tempo_1a_resposta_min"].median(), 1),
        "tmpr_util_mediana_min": round(tempos["tempo_1a_resposta_util_min"].median(), 1)}])
    por_ano = por_ano.merge(
        tempos.groupby("ano")["tempo_1a_resposta_min"].median().div(60).round(1)
        .rename("tmpr_mediana_h").reset_index(), on="ano", how="left")

    ok = all(c[1] == "OK" for c in checks)
    linhas = [f"# Validação da carga — execução {registro.id_execucao()}", "",
              f"Resultado geral: **{'APROVADA' if ok else 'COM FALHAS'}**", "",
              "| Verificação | Resultado | Obtido |", "|---|---|---|"]
    linhas += [f"| {n} | {r} | {o} |" for n, r, o, _ in checks]
    linhas += ["", "## KPIs calculados no DW", "",
               "Tempos médios (TMA e TMPR) sobre os chamados encerrados; flags valem só para encerrados.", "",
               kpis.to_markdown(index=False), "", "Medianas (menos sensíveis a casos longos):", "",
               medianas.to_markdown(index=False),
               "", "## Por ano de abertura", "", por_ano.to_markdown(index=False), ""]
    caminho = config.LOG_DIR / f"validacao_{registro.id_execucao()}.md"
    caminho.write_text("\n".join(linhas), encoding="utf-8")
    log.info(f"Relatório de validação: {caminho}")
    return ok
