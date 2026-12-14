"""
EVIDÊNCIAS — exemplos de dados ANTES (origem/staging) e DEPOIS (DW) das
transformações, gravados em documentacao/antes_depois.md para a apresentação.
"""
import pandas as pd
from sqlalchemy import text

import config
from etl import registro

SQL_DEPOIS = """
SELECT f.id_chamado, ta.data AS data_abertura, f.dt_abertura, f.dt_1a_resposta, f.dt_encerramento,
       c.area, c.problema, c.prioridade, c.sla_descricao, l.predio, so.centro, so.setor,
       a.tecnico, a.nivel, s.status, s.situacao, f.qtd_interacoes, f.qtd_tecnicos,
       f.tempo_1a_resposta_min, f.tempo_1a_resposta_util_min, f.tempo_atendimento_min,
       f.tempo_atendimento_util_min, f.sla_meta_min, f.sla_meta_util_min,
       f.flag_sla_ok, f.flag_sla_resposta_ok, f.flag_fcr, f.flag_reaberto, ta.periodo_academico
FROM fato_atendimento f
JOIN dim_tempo ta ON ta.sk_tempo = f.sk_data_abertura
JOIN dim_categoria c ON c.sk_categoria = f.sk_categoria
JOIN dim_local l ON l.sk_local = f.sk_local
JOIN dim_solicitante so ON so.sk_solicitante = f.sk_solicitante
JOIN dim_atendente a ON a.sk_atendente = f.sk_atendente
JOIN dim_status s ON s.sk_status = f.sk_status
WHERE f.id_chamado = :id
"""


def _md(df: pd.DataFrame, max_txt=70) -> str:
    df = df.copy()
    for c in df.columns:
        if df[c].dtype == object:
            df[c] = df[c].astype(str).str.replace(r"\s+", " ", regex=True).str.replace("|", "/").str.slice(0, max_txt)
    return df.to_markdown(index=False)


def _vertical(df: pd.DataFrame) -> str:
    return _md(df.T.reset_index().set_axis(["coluna", "valor"], axis=1), 90)


def gerar(engine, raw: dict, limpo: dict, fato: pd.DataFrame):
    ch_raw, oc_raw = raw["chamado"], raw["ocorrencia"]
    fat = fato.set_index("id_chamado")

    # exemplo 1: chamado com HTML na descrição, encerrado, reaberto
    com_html = ch_raw[ch_raw["descricao"].str.contains("<p>", na=False)]["id"]
    reab = fat.index[fat["flag_reaberto"].fillna(0).eq(1)]
    ex1 = int(next(i for i in com_html if i in set(reab)))
    # exemplo 2: chamado com FCR e SLA ok
    ok = fat.index[(fat["flag_fcr"].fillna(0).eq(1)) & (fat["flag_sla_ok"].fillna(0).eq(1))]
    ex2 = int(next(i for i in com_html if i in set(ok)))

    partes = [f"# Exemplos de dados antes e depois das transformações",
              f"_Gerado na execução {registro.id_execucao()}_", ""]
    with engine.connect() as con:
        for n, ex in [(1, ex1), (2, ex2)]:
            partes += [f"## Exemplo {n} — chamado {ex}", "", "### ANTES — `chamado` na origem", "",
                       _vertical(ch_raw[ch_raw["id"] == ex]), "",
                       "### ANTES — `ocorrencia` na origem (datas em UTC)", "",
                       _md(oc_raw[oc_raw["chamado"] == ex][["id", "data", "operador", "descricao"]]), "",
                       "### DEPOIS — linha da `fato_atendimento` com as dimensões", "",
                       _vertical(pd.read_sql(text(SQL_DEPOIS), con, params={"id": ex})), ""]

    # exemplo 3: registros removidos
    removidos = sorted(set(ch_raw["id"]) - set(limpo["chamado"]["id"]))[:6]
    partes += ["## Exemplo 3 — chamados removidos (teste e cancelados por duplicidade)", "",
               _md(ch_raw[ch_raw["id"].isin(removidos)][["id", "descricao", "status", "usuario", "data"]]), ""]

    # exemplo 4: códigos decodificados
    partes += ["## Exemplo 4 — códigos decodificados", "",
               "| Tabela | Antes | Depois |", "|---|---|---|",
               "| problema.prioridade | N / A / U | Normal / Alta / Urgente |",
               "| usuario.funcao | A / O / M | Administrador / Operador / Comum → nível N2 / N1 |",
               "| status (9 valores) | Aguardando, Em atendimento, Agendado… | situação: Em aberto / Encerrado / Cancelado / Não solucionado |",
               "| sla (id) | 17 | 4320 min — '3 dias' (desnormalizado na dim_categoria) |",
               "| meta de SLA | 4320 min ('3 dias', tempo corrido) | 1980 min úteis = 3 dias úteis de 11 h (sla_meta_util_min) |", ""]

    config.DOCS_DIR.mkdir(parents=True, exist_ok=True)
    caminho = config.DOCS_DIR / "antes_depois.md"
    caminho.write_text("\n".join(partes), encoding="utf-8")
    return caminho, ex1, ex2
