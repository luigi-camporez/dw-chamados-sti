# Registro de transformações — execução 20261209_142536

| # | Etapa | Tabela | Regra aplicada | Linhas afetadas | Detalhe |
|---|---|---|---|---:|---|
| 1 | 1-Extração | area | Extraída da fonte 'dump' | 5 | 3 colunas |
| 2 | 1-Extração | chamado | Extraída da fonte 'dump' | 6.218 | 14 colunas |
| 3 | 1-Extração | ocorrencia | Extraída da fonte 'dump' | 18.689 | 5 colunas |
| 4 | 1-Extração | predio | Extraída da fonte 'dump' | 26 | 3 colunas |
| 5 | 1-Extração | problema | Extraída da fonte 'dump' | 31 | 6 colunas |
| 6 | 1-Extração | setor | Extraída da fonte 'dump' | 43 | 4 colunas |
| 7 | 1-Extração | sla | Extraída da fonte 'dump' | 21 | 3 colunas |
| 8 | 1-Extração | status | Extraída da fonte 'dump' | 9 | 4 colunas |
| 9 | 1-Extração | usuario | Extraída da fonte 'dump' | 627 | 6 colunas |
| 10 | 1-Extração | feriados (fonte externa) | Feriados nacionais calculados (fixos + móveis pela Páscoa) | 123 |  |
| 11 | 1-Extração | calendario_academico (fonte externa) | Períodos do calendário acadêmico lidos do seed | 22 |  |
| 12 | 1-Extração | predios_ufes_alegre (fonte externa) | Posição dos prédios lida do Mapa do Campus Alegre (UFES) | 20 |  |
| 13 | 2-Transformação | chamado | Remoção de HTML/entidades/espaços em 'descricao' | 5.988 |  |
| 14 | 2-Transformação | chamado | Remoção de HTML/entidades/espaços em 'solucao' | 262 |  |
| 15 | 2-Transformação | ocorrencia | Remoção de HTML/entidades/espaços em 'descricao' | 568 |  |
| 16 | 2-Transformação | chamado | Conversão de 'data' de UTC para America/Sao_Paulo | 6.218 | o mysqldump exporta TIMESTAMP em UTC |
| 17 | 2-Transformação | ocorrencia | Conversão de 'data' de UTC para America/Sao_Paulo | 18.689 |  |
| 18 | 2-Transformação | chamado | Remoção de chamados de teste (descrição = 'teste') | 24 |  |
| 19 | 2-Transformação | ocorrencia | Remoção das ocorrências dos chamados de teste | 57 |  |
| 20 | 2-Transformação | ocorrencia | Remoção de ocorrências de teste em chamados reais | 17 |  |
| 21 | 2-Transformação | ocorrencia | Remoção de ocorrências duplicadas (mesmo texto no mesmo minuto) | 77 |  |
| 22 | 2-Transformação | chamado | Remoção de chamados cancelados por duplicidade | 21 | cancelado + (repetido em até 24h ou ocorrência 'duplicado') |
| 23 | 2-Transformação | chamado | Solução vazia marcada como 'Não informado' | 165 |  |
| 24 | 2-Transformação | chamado | Colunas descartadas: patrimonio. anexo. ramal | 6.173 | patrimonio 77% vazio; anexo/ramal sem uso analítico |
| 25 | 2-Transformação | problema | Decodificação de prioridade (N/A/U -> Normal/Alta/Urgente) | 31 |  |
| 26 | 2-Transformação | usuario | Decodificação de função (A/O/M -> Administrador/Operador/Comum) | 627 |  |
| 27 | 2-Transformação | ocorrencia | Encerramento = mensagem de sistema exata ('Chamado encerrado [com sucesso]') | 6.141 | 10 textos com 'encerrad' não contam (ex.: 'o chamado pode ser encerrado') |
| 28 | 2-Transformação | ocorrencia | Classificação: auditoria automática ('o campo X foi alterado') | 72 | não conta como resposta nem reabertura |
| 29 | 2-Transformação | usuario | Identificação de técnicos pelas ocorrências | 33 |  |
| 30 | 2-Transformação | fato_atendimento | Reabertura: atendimento entre o 1º e o último encerramento ou pedido de reabertura após o encerramento | 104 | 117 chamados com 2+ encerramentos; 15 deles sem atendimento no meio (clique duplo) não contam |
| 31 | 2-Transformação | fato_atendimento | 'dt_1a_resposta' anterior à abertura -> nulo | 0 |  |
| 32 | 2-Transformação | fato_atendimento | 'dt_encerramento' anterior à abertura -> nulo | 0 |  |
| 33 | 2-Transformação | fato_atendimento | Cálculo de TMPR em horas úteis (mesmo expediente do TMA) | 6.125 |  |
| 34 | 2-Transformação | fato_atendimento | Cálculo de TMA corrido e em horas úteis (7h–18h. seg–sex. sem feriados) | 6.134 |  |
| 35 | 2-Transformação | dim_tempo | Calendário gerado + feriados + período acadêmico integrados | 3.653 |  |
| 36 | 2-Transformação | dim_categoria | Desnormalização problema + área + SLA (hierarquia Área › Problema) | 32 |  |
| 37 | 2-Transformação | dim_local | Hierarquia Campus › Prédio | 27 |  |
| 38 | 2-Transformação | dim_local | Integração: posição dos prédios no mapa do campus | 20 | 20 de 26 prédios com posição; os demais ficam fora do mapa |
| 39 | 2-Transformação | dim_solicitante | Integração usuário + setor + centro (grão: par usuário–setor dos chamados) | 774 |  |
| 40 | 2-Transformação | dim_atendente | Técnicos que encerraram chamados; nível N2 = perfil Administrador/Operador. N1 = demais | 31 |  |
| 41 | 2-Transformação | dim_status | Agrupamento de status em situação (Encerrado/Cancelado/Em aberto…) | 10 |  |
| 42 | 2-Transformação | fato_atendimento | flag_sla_ok: tempo de solução (util) <= meta do problema na mesma unidade | 6.016 | só encerrados; metas >= 24 h convertidas para dias úteis de 11 h |
| 43 | 2-Transformação | fato_atendimento | flag_sla_resposta_ok: tempo de 1ª resposta (util) <= meta do problema | 6.016 | só encerrados |
| 44 | 2-Transformação | fato_atendimento | flag_fcr: encerrado por 1 técnico. sem reabertura e sem troca de área | 6.016 |  |
| 45 | 2-Transformação | fato_atendimento | flag_reaberto: reaberto entre encerrados (ver regra de reabertura) | 103 |  |
| 46 | 3-Carga | stg_* | Staging recarregado (cópia das 9 tabelas de origem) | 25.669 |  |
| 47 | 3-Carga | dim_tempo | Carga da dimensão | 3.653 |  |
| 48 | 3-Carga | dim_categoria | Carga da dimensão | 32 |  |
| 49 | 3-Carga | dim_local | Carga da dimensão | 27 |  |
| 50 | 3-Carga | dim_solicitante | Carga da dimensão | 774 |  |
| 51 | 3-Carga | dim_atendente | Carga da dimensão | 31 |  |
| 52 | 3-Carga | dim_status | Carga da dimensão | 10 |  |
| 53 | 3-Carga | fato_atendimento | Carga da tabela fato | 6.173 |  |
