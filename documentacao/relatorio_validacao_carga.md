# Validação da carga — execução 20261209_142536

Resultado geral: **APROVADA**

| Verificação | Resultado | Obtido |
|---|---|---|
| Chamados: staging − removidos declarados = fato | OK | 6218 − (24 teste + 21 duplicidade) = 6173 |
| IDs ausentes na fato = exatamente os removidos declarados | OK | 45 ausentes / 45 declarados |
| Nenhum chamado na fato sem origem no staging | OK | 0 |
| Fato sem chamado duplicado (grão = 1 chamado) | OK | 6173 distintos |
| Interações na fato = ocorrências tratadas (sem auditoria) | OK | 18441 / 18441 |
| Integridade sk_data_abertura -> dim_tempo | OK | 0 órfãos |
| Integridade sk_data_1a_resposta -> dim_tempo | OK | 0 órfãos |
| Integridade sk_data_encerramento -> dim_tempo | OK | 0 órfãos |
| Integridade sk_categoria -> dim_categoria | OK | 0 órfãos |
| Integridade sk_local -> dim_local | OK | 0 órfãos |
| Integridade sk_solicitante -> dim_solicitante | OK | 0 órfãos |
| Integridade sk_atendente -> dim_atendente | OK | 0 órfãos |
| Integridade sk_status -> dim_status | OK | 0 órfãos |
| dim_categoria tem membro 'desconhecido' (-1) | OK | 1 |
| dim_local tem membro 'desconhecido' (-1) | OK | 1 |
| dim_solicitante tem membro 'desconhecido' (-1) | OK | 1 |
| dim_atendente tem membro 'desconhecido' (-1) | OK | 1 |
| dim_status tem membro 'desconhecido' (-1) | OK | 1 |
| Domínio de flag_sla_ok em {0,1,nulo} | OK | 0 fora do domínio |
| Domínio de flag_sla_resposta_ok em {0,1,nulo} | OK | 0 fora do domínio |
| Domínio de flag_fcr em {0,1,nulo} | OK | 0 fora do domínio |
| Domínio de flag_reaberto em {0,1,nulo} | OK | 0 fora do domínio |
| Domínio de flag_solucao_informada em {0,1,nulo} | OK | 0 fora do domínio |
| Tempos não negativos | OK | 0 |
| Todo chamado encerrado tem data de encerramento | OK | 0 sem data |
| Flags de KPI nulas fora dos encerrados | OK | 0 preenchidas indevidamente |
| Flags de KPI preenchidas em todo encerrado | OK | 0 nulas |
| Reaberto nunca conta como FCR | OK | 0 |
| TMPR útil <= TMPR corrido | OK | 0 |
| Meta em minutos úteis <= meta original | OK | 0 |
| Chamados em aberto sem data de encerramento | OK | 0 |
| Tempo útil <= tempo corrido | OK | 0 |
| Toda abertura cai no calendário (dim_tempo) | OK | 0 |
| Posição dos prédios dentro da imagem do mapa | OK | 0 fora |
| Área do campus coerente com a posição no mapa | OK | 0 incoerentes |

## KPIs calculados no DW

Tempos médios (TMA e TMPR) sobre os chamados encerrados; flags valem só para encerrados.

|   volume_chamados |   encerrados |   tma_horas |   tma_util_horas |   tmpr_horas |   tmpr_util_horas |   pct_sla_solucao |   pct_sla_resposta |   pct_fcr |   pct_reabertura |
|------------------:|-------------:|------------:|-----------------:|-------------:|------------------:|------------------:|-------------------:|----------:|-----------------:|
|              6173 |         6016 |       299.1 |             94.8 |           38 |              12.2 |              63.3 |               85.8 |      72.5 |              1.7 |

Medianas (menos sensíveis a casos longos):

|   tma_util_mediana_h |   tmpr_mediana_min |   tmpr_util_mediana_min |
|---------------------:|-------------------:|------------------------:|
|                  4.8 |               71.4 |                      70 |

## Por ano de abertura

|   ano |   chamados |   pct_sla_solucao |   pct_sla_resposta |   pct_reabertura |   tmpr_media_h |   tmpr_mediana_h |
|------:|-----------:|------------------:|-------------------:|-----------------:|---------------:|-----------------:|
|  2017 |        428 |              57.7 |               91   |              2   |           44.7 |              0.9 |
|  2018 |        681 |              55   |               91.4 |              1.2 |           11.5 |              0.8 |
|  2019 |        806 |              67.4 |               85.1 |              2.5 |           21.3 |              1.9 |
|  2020 |        204 |              54.2 |               76.1 |              1   |           47.1 |              3.3 |
|  2021 |        346 |              46.8 |               79.4 |              0.6 |           25.2 |              3.1 |
|  2022 |        889 |              55.6 |               73.5 |              1.9 |          146.4 |              2.7 |
|  2023 |        791 |              65   |               88.4 |              1.3 |           10.3 |              1.1 |
|  2024 |        805 |              68.9 |               88.3 |              1.9 |           34.6 |              1.1 |
|  2025 |        725 |              76.8 |               93.1 |              2.1 |            8.4 |              0.5 |
|  2026 |        498 |              70.4 |               85.4 |              1.4 |            5   |              0.9 |
