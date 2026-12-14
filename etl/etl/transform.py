"""
TRANSFORMAÇÃO — limpeza, padronização, integração e montagem do esquema
estrela definido na Entrega 1 (1 fato + 6 dimensões, grão = 1 chamado).

Todas as regras ficam registradas em etl/registro.py.
"""
import html
import logging
import re
from datetime import datetime, time, timedelta

import numpy as np
import pandas as pd

import config
from etl import mapa_campus, registro

log = logging.getLogger("etl")
T = "2-Transformação"

RE_TAG = re.compile(r"<[^>]+>")
RE_ESPACOS = re.compile(r"\s+")
RE_TESTE = re.compile(r"^(chamado (de )?)?(teste|testando|test)[\s.!0-9]*$")
RE_AUDITORIA = re.compile(r"^(o campo \w+ foi alterado\.?\s*)+$")
# Mensagem que o sistema grava ao encerrar ("Chamado encerrado com sucesso." / "Chamado encerrado").
# Regra exata: frases como "o chamado pode ser encerrado" ou "será encerrado" NÃO são encerramento.
RE_ENCERRAMENTO = re.compile(r"^chamado encerrado( com sucesso)?\.?$")
RE_REABERTURA = re.compile(r"reabert")


def sla_em_minutos_uteis(sla_min: pd.Series) -> pd.Series:
    """Converte a meta da tabela sla para minutos úteis.
    Metas de 24 h ou mais são lidas como dias úteis ("3 dias" = 3 x 660 min);
    metas menores já são horas de expediente e ficam como estão."""
    sla_min = pd.Series(sla_min, dtype="float64")
    return sla_min.where(sla_min < 1440, sla_min / 1440 * config.MINUTOS_DIA_UTIL)

PRIORIDADE = {"N": "Normal", "A": "Alta", "U": "Urgente"}
PERFIL = {"A": "Administrador", "O": "Operador", "M": "Comum"}


# =====================================================================
# Funções auxiliares
# =====================================================================
def limpar_texto(s):
    """Remove HTML, entidades (&nbsp; etc.) e espaços repetidos."""
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return ""
    s = html.unescape(RE_TAG.sub(" ", str(s)))
    return RE_ESPACOS.sub(" ", s).strip()


def utc_para_local(serie: pd.Series) -> pd.Series:
    dt = pd.to_datetime(serie, errors="coerce").dt.tz_localize(config.FUSO_ORIGEM)
    return dt.dt.tz_convert(config.FUSO_LOCAL).dt.tz_localize(None)


def minutos_uteis(inicio: datetime, fim: datetime, dias_nao_uteis: set) -> float:
    """Minutos dentro do expediente (seg-sex, fora de feriados) entre duas datas."""
    if pd.isna(inicio) or pd.isna(fim) or fim <= inicio:
        return 0.0 if (not pd.isna(inicio) and not pd.isna(fim)) else np.nan
    total = 0.0
    dia = inicio.date()
    while dia <= fim.date():
        if dia.weekday() < 5 and dia not in dias_nao_uteis:
            ini_exp = datetime.combine(dia, time(config.EXPEDIENTE_INICIO))
            fim_exp = datetime.combine(dia, time(config.EXPEDIENTE_FIM))
            a, b = max(inicio, ini_exp), min(fim, fim_exp)
            if b > a:
                total += (b - a).total_seconds() / 60
        dia += timedelta(days=1)
    return round(total, 2)


# =====================================================================
# 1) LIMPEZA / PADRONIZAÇÃO (staging tratado)
# =====================================================================
def limpar(dfs: dict) -> dict:
    d = {k: v.copy() for k, v in dfs.items()}
    ch, oc = d["chamado"], d["ocorrencia"]

    # --- textos: HTML -> texto puro
    for df, col, nome in [(ch, "descricao", "chamado"), (ch, "solucao", "chamado"),
                          (oc, "descricao", "ocorrencia")]:
        original = df[col].fillna("").astype(str)
        df[col] = df[col].map(limpar_texto)
        registro.registrar(T, nome, f"Remoção de HTML/entidades/espaços em '{col}'",
                           int((original != df[col]).sum()))

    # --- fuso horário: UTC -> America/Sao_Paulo
    ch["data_utc"], oc["data_utc"] = ch["data"], oc["data"]
    ch["data"] = utc_para_local(ch["data"])
    oc["data"] = utc_para_local(oc["data"])
    registro.registrar(T, "chamado", "Conversão de 'data' de UTC para America/Sao_Paulo", len(ch),
                       "o mysqldump exporta TIMESTAMP em UTC")
    registro.registrar(T, "ocorrencia", "Conversão de 'data' de UTC para America/Sao_Paulo", len(oc))

    # --- chamados de teste (e as ocorrências deles)
    teste = ch["descricao"].str.lower().str.match(RE_TESTE)
    ids_teste = set(ch.loc[teste, "id"])
    ch = ch[~teste]
    oc_antes = len(oc)
    oc = oc[~oc["chamado"].isin(ids_teste)]
    registro.registrar(T, "chamado", "Remoção de chamados de teste (descrição = 'teste')", len(ids_teste))
    registro.registrar(T, "ocorrencia", "Remoção das ocorrências dos chamados de teste", oc_antes - len(oc))

    # --- ocorrências de teste em chamados reais
    oc_teste = oc["descricao"].str.lower().str.match(RE_TESTE)
    oc = oc[~oc_teste]
    registro.registrar(T, "ocorrencia", "Remoção de ocorrências de teste em chamados reais", int(oc_teste.sum()))

    # --- ocorrências duplicadas (mesmo chamado, operador, texto e minuto: clique duplo)
    chave = [oc["chamado"], oc["operador"], oc["descricao"], oc["data"].dt.floor("min")]
    dup = pd.DataFrame({"a": chave[0], "b": chave[1], "c": chave[2], "d": chave[3]}).duplicated()
    oc = oc[~dup.values]
    registro.registrar(T, "ocorrencia", "Remoção de ocorrências duplicadas (mesmo texto no mesmo minuto)",
                       int(dup.sum()))

    # --- chamados cancelados por duplicidade
    ch = ch.sort_values("data")
    ch["_ant"] = ch.groupby(["usuario", "problema", "descricao"])["data"].shift(1)
    repetido = (ch["data"] - ch["_ant"]) <= pd.Timedelta(hours=config.JANELA_DUPLICIDADE_HORAS)
    cita_dup = ch["id"].isin(oc.loc[oc["descricao"].str.lower().str.contains("duplicad"), "chamado"])
    dup_ch = (ch["status"] == config.STATUS_CANCELADO) & (repetido | cita_dup)
    ids_dup = set(ch.loc[dup_ch, "id"])
    ch = ch[~dup_ch].drop(columns="_ant")
    oc = oc[~oc["chamado"].isin(ids_dup)]
    registro.registrar(T, "chamado", "Remoção de chamados cancelados por duplicidade", len(ids_dup),
                       f"cancelado + (repetido em até {config.JANELA_DUPLICIDADE_HORAS}h ou ocorrência 'duplicado')")

    # --- solução ausente
    sem_sol = ch["solucao"].eq("")
    ch["solucao"] = ch["solucao"].mask(sem_sol, "Não informado")
    ch["flag_solucao_informada"] = (~sem_sol).astype(int)
    registro.registrar(T, "chamado", "Solução vazia marcada como 'Não informado'", int(sem_sol.sum()))

    # --- patrimônio descartado (77% vazio)
    pct = (ch["patrimonio"].fillna("").str.strip() == "").mean() * 100
    ch = ch.drop(columns=["patrimonio", "anexo", "ramal"])
    registro.registrar(T, "chamado", "Colunas descartadas: patrimonio, anexo, ramal", len(ch),
                       f"patrimonio {pct:.0f}% vazio; anexo/ramal sem uso analítico")

    # --- decodificação de códigos
    d["problema"]["prioridade"] = d["problema"]["prioridade"].map(PRIORIDADE)
    registro.registrar(T, "problema", "Decodificação de prioridade (N/A/U -> Normal/Alta/Urgente)",
                       len(d["problema"]))
    d["usuario"]["perfil"] = d["usuario"]["funcao"].map(PERFIL)
    registro.registrar(T, "usuario", "Decodificação de função (A/O/M -> Administrador/Operador/Comum)",
                       len(d["usuario"]))
    for t in ["usuario", "setor", "predio", "problema", "area", "status"]:
        d[t]["nome"] = d[t]["nome"].astype(str).str.strip()

    d["chamado"], d["ocorrencia"] = ch.reset_index(drop=True), oc.reset_index(drop=True)
    # ids removidos por motivo: usados na validação para reconciliar staging x fato
    d["_removidos"] = {"teste": ids_teste, "duplicidade": ids_dup}
    return d


# =====================================================================
# 2) MÉTRICAS DERIVADAS DAS OCORRÊNCIAS (integração chamado x ocorrência)
# =====================================================================
def derivar_metricas(d: dict, dias_nao_uteis: set) -> pd.DataFrame:
    ch, oc, us = d["chamado"], d["ocorrencia"].copy(), d["usuario"]

    oc = oc.merge(ch[["id", "usuario"]].rename(columns={"id": "chamado", "usuario": "solicitante"}),
                  on="chamado", how="inner")
    txt = oc["descricao"].str.lower()
    oc["auditoria"] = txt.str.match(RE_AUDITORIA)
    oc["encerramento"] = txt.str.match(RE_ENCERRAMENTO)
    falsos = txt.str.contains("encerrad") & ~oc["encerramento"]
    registro.registrar(T, "ocorrencia", "Encerramento = mensagem de sistema exata ('Chamado encerrado [com sucesso]')",
                       int(oc["encerramento"].sum()),
                       f"{int(falsos.sum())} textos com 'encerrad' não contam (ex.: 'o chamado pode ser encerrado')")
    oc["troca_area"] = txt.str.contains("alteração de área|encaminhad", regex=True)

    # técnico = quem já registrou ocorrência em chamado de outra pessoa, ou perfil A/O
    tecnicos = set(oc.loc[oc["operador"] != oc["solicitante"], "operador"])
    tecnicos |= set(us.loc[us["funcao"].isin(["A", "O"]), "id"])
    oc["tecnico"] = oc["operador"].isin(tecnicos)
    registro.registrar(T, "ocorrencia", "Classificação: auditoria automática ('o campo X foi alterado')",
                       int(oc["auditoria"].sum()), "não conta como resposta nem reabertura")
    registro.registrar(T, "usuario", "Identificação de técnicos pelas ocorrências", len(tecnicos))

    oc = oc.sort_values(["chamado", "data", "id"])
    util = oc[~oc["auditoria"]]

    m = pd.DataFrame({"id": ch["id"]})
    m["qtd_interacoes"] = m["id"].map(util.groupby("chamado").size()).fillna(0).astype(int)

    tec = util[util["tecnico"]]
    m["dt_1a_resposta"] = m["id"].map(tec.groupby("chamado")["data"].min())
    m["qtd_tecnicos"] = m["id"].map(tec.groupby("chamado")["operador"].nunique()).fillna(0).astype(int)

    enc = util[util["encerramento"]]
    primeiro_enc = enc.groupby("chamado")["data"].min()
    ultimo_enc = enc.groupby("chamado")["data"].max()
    ultima_oc = util.groupby("chamado")["data"].max()

    # reabertura: (a) houve atendimento real ENTRE o 1º e o último encerramento
    #   (o chamado foi fechado, voltou a ser trabalhado e foi fechado de novo), ou
    #   (b) depois do 1º encerramento alguém registrou pedido/aviso de reabertura.
    # Não contam: dois encerramentos seguidos sem nada no meio (clique duplo) e
    # notas registradas depois do encerramento sem reabrir (ex.: "adicionado patrimônio").
    pe = util["chamado"].map(primeiro_enc)
    ue = util["chamado"].map(ultimo_enc)
    entre = util[(util["data"] > pe) & (util["data"] < ue) & ~util["encerramento"]]
    pedido = util[(util["data"] > pe) & util["descricao"].str.lower().str.contains(RE_REABERTURA)]
    reabertos = set(entre["chamado"]) | set(pedido["chamado"])
    m["reaberto"] = m["id"].isin(reabertos)
    n_enc = enc.groupby("chamado").size()
    registro.registrar(T, "fato_atendimento", "Reabertura: atendimento entre o 1º e o último encerramento "
                       "ou pedido de reabertura após o encerramento", len(reabertos),
                       f"{int((n_enc >= 2).sum())} chamados com 2+ encerramentos; "
                       f"{int((n_enc >= 2).sum()) - len(set(entre['chamado']))} deles sem atendimento no meio "
                       "(clique duplo) não contam")
    m["troca_area"] = m["id"].isin(set(util.loc[util["troca_area"], "chamado"]))

    # atendente: técnico do encerramento; senão o último técnico que atuou
    enc_tec = enc[enc["tecnico"]].groupby("chamado")["operador"].last()
    ult_tec = tec.groupby("chamado")["operador"].last()
    m["id_atendente"] = m["id"].map(enc_tec).fillna(m["id"].map(ult_tec))

    m = m.merge(ch[["id", "status", "data"]], on="id")
    final = m["status"].isin([config.STATUS_ENCERRADO, config.STATUS_CANCELADO,
                              config.STATUS_NAO_SOLUCIONADO])
    dt_enc = np.where(m["status"].eq(config.STATUS_ENCERRADO),
                      m["id"].map(ultimo_enc).fillna(m["id"].map(ultima_oc)),
                      m["id"].map(ultima_oc))
    m["dt_encerramento"] = pd.to_datetime(pd.Series(dt_enc)).where(final)

    # inconsistências de tempo (evento antes da abertura)
    for col in ["dt_1a_resposta", "dt_encerramento"]:
        ruim = m[col].notna() & (m[col] < m["data"])
        m.loc[ruim, col] = pd.NaT
        registro.registrar(T, "fato_atendimento", f"'{col}' anterior à abertura -> nulo", int(ruim.sum()))

    m["tempo_1a_resposta_min"] = ((m["dt_1a_resposta"] - m["data"]).dt.total_seconds() / 60).round(2)
    m["tempo_atendimento_min"] = ((m["dt_encerramento"] - m["data"]).dt.total_seconds() / 60).round(2)
    m["tempo_atendimento_util_min"] = [minutos_uteis(a, b, dias_nao_uteis)
                                       for a, b in zip(m["data"], m["dt_encerramento"])]
    m["tempo_1a_resposta_util_min"] = [minutos_uteis(a, b, dias_nao_uteis)
                                       for a, b in zip(m["data"], m["dt_1a_resposta"])]
    registro.registrar(T, "fato_atendimento", "Cálculo de TMPR em horas úteis (mesmo expediente do TMA)",
                       int(m["dt_1a_resposta"].notna().sum()))
    registro.registrar(T, "fato_atendimento",
                       "Cálculo de TMA corrido e em horas úteis "
                       f"({config.EXPEDIENTE_INICIO}h–{config.EXPEDIENTE_FIM}h, seg–sex, sem feriados)",
                       int(m["dt_encerramento"].notna().sum()))
    return m.drop(columns=["status", "data"])


# =====================================================================
# 3) DIMENSÕES
# =====================================================================
def _com_desconhecido(df: pd.DataFrame, sk: str, valores: dict) -> pd.DataFrame:
    linha = {c: valores.get(c) for c in df.columns}
    linha[sk] = -1
    return pd.concat([pd.DataFrame([linha]), df], ignore_index=True)


def dim_tempo(feriados: pd.DataFrame, cal: pd.DataFrame) -> pd.DataFrame:
    datas = pd.date_range(config.CALENDARIO_INICIO, config.CALENDARIO_FIM, freq="D")
    meses = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto",
             "Setembro", "Outubro", "Novembro", "Dezembro"]
    dias = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    df = pd.DataFrame({"data": datas})
    df["sk_tempo"] = df["data"].dt.strftime("%Y%m%d").astype(int)
    df["ano"] = df["data"].dt.year
    df["semestre"] = np.where(df["data"].dt.month <= 6, 1, 2)
    df["trimestre"] = df["data"].dt.quarter
    df["mes"] = df["data"].dt.month
    df["nome_mes"] = df["mes"].map(lambda m: meses[m - 1])
    df["ano_mes"] = df["data"].dt.strftime("%Y-%m")
    df["dia"] = df["data"].dt.day
    df["dia_semana"] = df["data"].dt.weekday + 1
    df["nome_dia_semana"] = df["data"].dt.weekday.map(lambda w: dias[w])
    df["fim_de_semana"] = (df["data"].dt.weekday >= 5).astype(int)

    fer = feriados.assign(data=pd.to_datetime(feriados["data"])).drop_duplicates("data")
    df = df.merge(fer[["data", "feriado"]], on="data", how="left")
    df["flag_feriado"] = df["feriado"].notna().astype(int)
    df["feriado"] = df["feriado"].fillna("")
    df["dia_util"] = ((df["fim_de_semana"] == 0) & (df["flag_feriado"] == 0)).astype(int)

    df["periodo_academico"] = "Recesso/Férias"
    for r in cal.itertuples():
        df.loc[df["data"].between(r.inicio, r.fim), "periodo_academico"] = r.periodo
    df["data"] = df["data"].dt.date

    cols = ["sk_tempo", "data", "ano", "semestre", "trimestre", "mes", "nome_mes", "ano_mes", "dia",
            "dia_semana", "nome_dia_semana", "fim_de_semana", "flag_feriado", "feriado", "dia_util",
            "periodo_academico"]
    df = _com_desconhecido(df[cols], "sk_tempo",
                           {"nome_mes": "N/A", "ano_mes": "N/A", "nome_dia_semana": "N/A",
                            "feriado": "", "periodo_academico": "N/A"})
    registro.registrar(T, "dim_tempo", "Calendário gerado + feriados + período acadêmico integrados",
                       len(df))
    return df


def dim_categoria(d) -> pd.DataFrame:
    p = d["problema"].merge(d["area"][["id", "nome"]].rename(columns={"id": "area", "nome": "nome_area"}),
                            on="area", how="left")
    p = p.merge(d["sla"].rename(columns={"id": "sla", "tempo": "sla_minutos", "descricao": "sla_descricao"}),
                on="sla", how="left")
    df = pd.DataFrame({
        "id_problema": p["id"], "problema": p["nome"], "area": p["nome_area"],
        "prioridade": p["prioridade"], "sla_minutos": p["sla_minutos"], "sla_descricao": p["sla_descricao"],
    }).sort_values("id_problema").reset_index(drop=True)
    df.insert(0, "sk_categoria", range(1, len(df) + 1))
    df = _com_desconhecido(df, "sk_categoria", {"problema": "Não informado", "area": "Não informado",
                                               "prioridade": "Não informado", "sla_descricao": "N/A"})
    registro.registrar(T, "dim_categoria", "Desnormalização problema + área + SLA (hierarquia Área › Problema)",
                       len(df))
    return df


def dim_local(d, predios: pd.DataFrame) -> pd.DataFrame:
    p = d["predio"].sort_values("id")
    df = pd.DataFrame({"id_predio": p["id"], "campus": "Alegre", "predio": p["nome"]}).reset_index(drop=True)

    # integração com a posição dos prédios (Mapa do Campus Alegre da UFES)
    pos = predios[["id_predio", "latitude", "longitude", "area_campus", "fonte_posicao"]]
    sem_par = set(pos["id_predio"]) - set(df["id_predio"])
    if sem_par:
        log.warning(f"predios_ufes_alegre.csv tem ids sem prédio no helpdesk: {sorted(sem_par)}")
    df = df.merge(pos, on="id_predio", how="left")
    xy = [mapa_campus.posicao_no_mapa(i, la, lo, a)
          for i, la, lo, a in zip(df["id_predio"], df["latitude"], df["longitude"], df["area_campus"])]
    df["mapa_x"] = [x for x, _ in xy]
    df["mapa_y"] = [y for _, y in xy]
    df["area_campus"] = df["area_campus"].fillna("Sem posição no mapa")
    df[["mapa_x", "mapa_y"]] = df[["mapa_x", "mapa_y"]].astype("float64")

    df.insert(0, "sk_local", range(1, len(df) + 1))
    df = _com_desconhecido(df, "sk_local", {"campus": "Não informado", "predio": "Não informado",
                                            "area_campus": "Sem posição no mapa"})
    # a linha "Não informado" deixa as colunas como object; voltam a float para o CSV
    # sair com vírgula decimal (o Power BI lê os CSVs com cultura pt-BR)
    num = ["latitude", "longitude", "mapa_x", "mapa_y"]
    df[num] = df[num].apply(pd.to_numeric, errors="coerce").astype("float64")
    registro.registrar(T, "dim_local", "Hierarquia Campus › Prédio", len(df))
    com_pos = int(df["mapa_x"].notna().sum())
    registro.registrar(T, "dim_local", "Integração: posição dos prédios no mapa do campus", com_pos,
                       f"{com_pos} de {len(df) - 1} prédios com posição; os demais ficam fora do mapa")
    return df


def dim_solicitante(d) -> pd.DataFrame:
    pares = d["chamado"][["usuario", "setor"]].drop_duplicates()
    pares = pares.merge(d["usuario"][["id", "nome", "perfil"]], left_on="usuario", right_on="id", how="left")
    pares = pares.merge(d["setor"][["id", "nome", "centro"]].rename(columns={"id": "sid", "nome": "nome_setor"}),
                        left_on="setor", right_on="sid", how="left")
    df = pd.DataFrame({
        "id_usuario": pares["usuario"], "usuario": pares["nome"], "perfil_usuario": pares["perfil"],
        "id_setor": pares["setor"], "setor": pares["nome_setor"], "centro": pares["centro"],
    }).sort_values(["centro", "setor", "usuario"]).reset_index(drop=True)
    df.insert(0, "sk_solicitante", range(1, len(df) + 1))
    df = _com_desconhecido(df, "sk_solicitante", {"usuario": "Não informado", "perfil_usuario": "N/A",
                                                 "setor": "Não informado", "centro": "Não informado"})
    registro.registrar(T, "dim_solicitante",
                       "Integração usuário + setor + centro (grão: par usuário–setor dos chamados)", len(df))
    return df


def dim_atendente(d, metricas) -> pd.DataFrame:
    ids = metricas["id_atendente"].dropna().astype(int).unique()
    u = d["usuario"][d["usuario"]["id"].isin(ids)].sort_values("nome")
    df = pd.DataFrame({
        "id_usuario": u["id"], "tecnico": u["nome"], "perfil_sistema": u["perfil"],
        "nivel": np.where(u["funcao"].isin(["A", "O"]), "N2", "N1"),
    }).reset_index(drop=True)
    df.insert(0, "sk_atendente", range(1, len(df) + 1))
    df = _com_desconhecido(df, "sk_atendente", {"tecnico": "Não atribuído", "perfil_sistema": "N/A",
                                               "nivel": "Não atribuído"})
    registro.registrar(T, "dim_atendente",
                       "Técnicos que encerraram chamados; nível N2 = perfil Administrador/Operador, N1 = demais",
                       len(df))
    return df


def dim_status(d) -> pd.DataFrame:
    s = d["status"].sort_values("id")
    grupo = {3: "Encerrado", 4: "Cancelado", 9: "Não solucionado"}
    df = pd.DataFrame({
        "id_status": s["id"], "status": s["nome"],
        "situacao": s["id"].map(grupo).fillna("Em aberto"),
        "flag_final": (s["operadorOcorrer"] == 0).astype(int),
    }).reset_index(drop=True)
    df.insert(0, "sk_status", range(1, len(df) + 1))
    df = _com_desconhecido(df, "sk_status", {"status": "Não informado", "situacao": "Não informado"})
    registro.registrar(T, "dim_status", "Agrupamento de status em situação (Encerrado/Cancelado/Em aberto…)",
                       len(df))
    return df


# =====================================================================
# 4) FATO
# =====================================================================
def _sk(serie, dim, nat, sk):
    mapa = dict(zip(dim[nat], dim[sk]))
    return serie.map(mapa).fillna(-1).astype(int)


def _sk_tempo(serie):
    return pd.to_datetime(serie).dt.strftime("%Y%m%d").fillna("-1").astype(int)


def fato_atendimento(d, m, dims) -> pd.DataFrame:
    ch = d["chamado"].merge(m, on="id", how="left")
    cat = dims["dim_categoria"]
    sol = dims["dim_solicitante"]

    f = pd.DataFrame({"id_chamado": ch["id"]})
    f["sk_data_abertura"] = _sk_tempo(ch["data"])
    f["sk_data_1a_resposta"] = _sk_tempo(ch["dt_1a_resposta"])
    f["sk_data_encerramento"] = _sk_tempo(ch["dt_encerramento"])
    f["sk_categoria"] = _sk(ch["problema"], cat, "id_problema", "sk_categoria")
    f["sk_local"] = _sk(ch["predio"], dims["dim_local"], "id_predio", "sk_local")
    chave_sol = dict(zip(zip(sol["id_usuario"], sol["id_setor"]), sol["sk_solicitante"]))
    f["sk_solicitante"] = [chave_sol.get((u, s), -1) for u, s in zip(ch["usuario"], ch["setor"])]
    f["sk_atendente"] = _sk(ch["id_atendente"], dims["dim_atendente"], "id_usuario", "sk_atendente")
    f["sk_status"] = _sk(ch["status"], dims["dim_status"], "id_status", "sk_status")

    f["dt_abertura"] = ch["data"]
    f["dt_1a_resposta"] = ch["dt_1a_resposta"]
    f["dt_encerramento"] = ch["dt_encerramento"]
    f["hora_abertura"] = ch["data"].dt.hour

    # ---- medidas
    sla_min = ch["problema"].map(dict(zip(cat["id_problema"], cat["sla_minutos"])))
    encerrado = ch["status"].eq(config.STATUS_ENCERRADO)
    f["qtd_chamados"] = 1
    f["qtd_interacoes"] = ch["qtd_interacoes"]
    f["qtd_tecnicos"] = ch["qtd_tecnicos"]
    f["tempo_1a_resposta_min"] = ch["tempo_1a_resposta_min"]
    f["tempo_1a_resposta_util_min"] = ch["tempo_1a_resposta_util_min"]
    f["tempo_atendimento_min"] = ch["tempo_atendimento_min"]
    f["tempo_atendimento_util_min"] = ch["tempo_atendimento_util_min"]
    f["sla_meta_min"] = sla_min
    f["sla_meta_util_min"] = sla_em_minutos_uteis(sla_min).round(2)

    # tempo e meta sempre na MESMA unidade (útil com útil, corrido com corrido)
    if config.SLA_BASE == "util":
        meta, t_sol, t_resp = f["sla_meta_util_min"], ch["tempo_atendimento_util_min"], ch["tempo_1a_resposta_util_min"]
    else:
        meta, t_sol, t_resp = f["sla_meta_min"], ch["tempo_atendimento_min"], ch["tempo_1a_resposta_min"]
    f["flag_sla_ok"] = (t_sol <= meta).astype("Int64").where(encerrado & t_sol.notna())
    f["flag_sla_resposta_ok"] = (t_resp <= meta).astype("Int64").where(encerrado & t_resp.notna())
    f["flag_reaberto"] = ch["reaberto"].astype("Int64").where(encerrado)
    f["flag_fcr"] = ((ch["qtd_tecnicos"] <= 1) & ~ch["reaberto"] & ~ch["troca_area"]) \
        .astype("Int64").where(encerrado)
    f["flag_solucao_informada"] = ch["flag_solucao_informada"]

    registro.registrar(T, "fato_atendimento",
                       f"flag_sla_ok: tempo de solução ({config.SLA_BASE}) <= meta do problema na mesma unidade",
                       int(f["flag_sla_ok"].notna().sum()),
                       "só encerrados; metas >= 24 h convertidas para dias úteis de "
                       f"{config.MINUTOS_DIA_UTIL // 60} h")
    registro.registrar(T, "fato_atendimento",
                       f"flag_sla_resposta_ok: tempo de 1ª resposta ({config.SLA_BASE}) <= meta do problema",
                       int(f["flag_sla_resposta_ok"].notna().sum()), "só encerrados")
    registro.registrar(T, "fato_atendimento",
                       "flag_fcr: encerrado por 1 técnico, sem reabertura e sem troca de área",
                       int(f["flag_fcr"].notna().sum()))
    registro.registrar(T, "fato_atendimento", "flag_reaberto: reaberto entre encerrados (ver regra de reabertura)",
                       int(f["flag_reaberto"].fillna(0).sum()))
    return f.sort_values("id_chamado").reset_index(drop=True)


# =====================================================================
def transformar(dfs: dict, feriados: pd.DataFrame, cal: pd.DataFrame, predios: pd.DataFrame):
    d = limpar(dfs)
    nao_uteis = set(pd.to_datetime(feriados["data"]).dt.date)
    m = derivar_metricas(d, nao_uteis)
    dims = {
        "dim_tempo": dim_tempo(feriados, cal),
        "dim_categoria": dim_categoria(d),
        "dim_local": dim_local(d, predios),
        "dim_solicitante": dim_solicitante(d),
        "dim_atendente": dim_atendente(d, m),
        "dim_status": dim_status(d),
    }
    fato = fato_atendimento(d, m, dims)
    return d, dims, fato
