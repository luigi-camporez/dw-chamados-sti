"""
FONTES COMPLEMENTARES — integradas à dimensão Tempo.

1) Feriados nacionais do Brasil (Lei 662/1949, Lei 6.802/1980 e
   Lei 14.759/2023 — Consciência Negra a partir de 2024), mais os pontos
   facultativos de Carnaval. Os móveis são calculados a partir da Páscoa.
   O resultado também é salvo em dados/complementares/feriados.csv.
2) Calendário acadêmico da UFES (dados/complementares/calendario_academico.csv):
   períodos letivos, recesso, suspensão na pandemia e ensino remoto.

E uma fonte integrada à dimensão Local:

3) Posição dos prédios do campus (dados/complementares/predios_ufes_alegre.csv):
   latitude/longitude tiradas do Mapa do Campus Alegre publicado pela UFES
   (Google My Maps), conferidas com o contorno dos prédios no OpenStreetMap.
"""
from datetime import date, timedelta

import pandas as pd

import config
from etl import registro


def pascoa(ano: int) -> date:
    """Algoritmo de Meeus/Jones/Butcher (calendário gregoriano)."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


def feriados(ano_ini: int, ano_fim: int) -> pd.DataFrame:
    linhas = []
    for ano in range(ano_ini, ano_fim + 1):
        p = pascoa(ano)
        fixos = [((1, 1), "Confraternização Universal"), ((4, 21), "Tiradentes"),
                 ((5, 1), "Dia do Trabalho"), ((9, 7), "Independência do Brasil"),
                 ((10, 12), "Nossa Senhora Aparecida"), ((11, 2), "Finados"),
                 ((11, 15), "Proclamação da República"), ((12, 25), "Natal")]
        if ano >= 2024:
            fixos.append(((11, 20), "Dia Nacional de Zumbi e da Consciência Negra"))
        for (m, d), nome in fixos:
            linhas.append((date(ano, m, d), nome, "Feriado nacional"))
        linhas += [
            (p - timedelta(days=48), "Carnaval (segunda)", "Ponto facultativo"),
            (p - timedelta(days=47), "Carnaval (terça)", "Ponto facultativo"),
            (p - timedelta(days=2), "Sexta-feira Santa", "Feriado nacional"),
            (p + timedelta(days=60), "Corpus Christi", "Ponto facultativo"),
        ]
    df = pd.DataFrame(linhas, columns=["data", "feriado", "tipo"]).sort_values("data")
    config.SEEDS_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(config.SEEDS_DIR / "feriados.csv", index=False)
    registro.registrar("1-Extração", "feriados (fonte externa)",
                       "Feriados nacionais calculados (fixos + móveis pela Páscoa)", len(df))
    return df


def calendario_academico() -> pd.DataFrame:
    df = pd.read_csv(config.SEEDS_DIR / "calendario_academico.csv", parse_dates=["inicio", "fim"])
    registro.registrar("1-Extração", "calendario_academico (fonte externa)",
                       "Períodos do calendário acadêmico lidos do seed", len(df))
    return df


def predios_campus() -> pd.DataFrame:
    df = pd.read_csv(config.SEEDS_DIR / "predios_ufes_alegre.csv", sep=";", encoding="utf-8")
    registro.registrar("1-Extração", "predios_ufes_alegre (fonte externa)",
                       "Posição dos prédios lida do Mapa do Campus Alegre (UFES)", len(df))
    return df
