# ETL — regras de negócio, transformações e dificuldades

Documentação do processo de ETL (Etapa 2). Como executar: ver o [README principal](../README.md).

## Fluxo do ETL

| Etapa | O que faz |
|---|---|
| 1. Extração | Lê as 9 tabelas (dump ou MySQL) e grava cópia fiel em `staging/raw` e nas tabelas `stg_*` do DW. Gera os feriados e lê o calendário acadêmico. |
| 2. Transformação | Limpa textos, converte fuso, remove testes e duplicidades, decodifica códigos, deriva tempos e flags a partir das ocorrências e monta dimensões e fato. |
| 3. Carga | Executa `data_warehouse/sql/ddl_dw.sql`, carrega as 6 dimensões e a fato (com chaves substitutas) e exporta CSVs. |
| 4. Validação | Roda 35 verificações SQL no DW carregado (reconciliação por ID, integridade, domínios, coerência das flags e dos tempos) e calcula os KPIs com média e mediana. |
| 5. Registro | Salva o registro das transformações (Markdown e tabela `etl_registro_transformacao`) e os exemplos antes/depois. |

## Principais transformações

| Regra | Linhas afetadas |
|---|---:|
| Datas convertidas de UTC para America/Sao_Paulo (chamado e ocorrência) | 24.907 |
| HTML/entidades removidos da descrição dos chamados | 5.988 |
| Chamados de teste removidos (e as 57 ocorrências deles) | 24 |
| Ocorrências de teste em chamados reais removidas | 17 |
| Ocorrências duplicadas (mesmo texto no mesmo minuto) removidas | 77 |
| Chamados cancelados por duplicidade removidos | 21 |
| Solução vazia → "Não informado" | 165 |
| Colunas descartadas: `patrimonio` (77% vazio), `anexo`, `ramal` | — |
| Prioridade N/A/U → Normal/Alta/Urgente; função A/O/M → perfil e nível | — |
| Ocorrências automáticas ("o campo X foi alterado") marcadas como auditoria | 72 |
| Encerramento = mensagem exata do sistema ("Chamado encerrado [com sucesso]") | 6.141 |
| Reaberturas derivadas das ocorrências (não existe campo na origem) | 104 |

Detalhes de cada execução: `etl/logs/transformacoes_*.md`.

## Posição dos prédios (mapa do campus)

- **Fonte:** `dados/complementares/predios_ufes_alegre.csv`, com latitude e longitude de cada prédio tiradas do Mapa do Campus Alegre publicado pela UFES (Google My Maps). As posições foram conferidas com o contorno dos prédios no OpenStreetMap e caem sobre o prédio certo.
- **Posições aproximadas:** Departamental I e II. O mapa da UFES marca os departamentos, não os prédios; usamos a média dos departamentos de cada um (Eng. de Alimentos, Eng. Rural e Biologia no I; Farmácia e Nutrição, Med. Veterinária e Matemática no II). A Planta Piloto usa o ponto geral da Área de Rive.
- **Sem posição:** CREAD, LTA, Nedtec, Guarita Polícia Militar, NEBES e Almoxarifado de Reagentes Controlados (63 chamados, 1% do total). Ficam como "Sem posição no mapa" e o cartão da página mostra quantos chamados ficam de fora.
- **Conversão para o mapa:** `etl/etl/mapa_campus.py` projeta latitude/longitude em metros e depois em pixels da imagem de fundo (1608 × 1200). Os prédios de Rive, a ~5 km da sede, vão para um quadro à parte, fora de escala. O mesmo módulo é usado pelo gerador da imagem (`etl/gerar_mapa_campus.py`), por isso as bolhas caem sempre sobre os prédios desenhados.
- **Imagem de fundo:** desenhada a partir do OpenStreetMap (contorno dos prédios, vias e área do campus), em `dados/complementares/osm_campus_alegre.txt`. Fica pronta em `dashboards/Chamados_STI.Report/StaticResources/RegisteredResources/MapaCampusAlegre.png`; só precisa ser gerada de novo se o enquadramento mudar.
- **Validação:** duas verificações novas — toda posição cai dentro da imagem, e a área do campus é coerente com a posição (35 verificações no total).

## Regras de negócio adotadas

- **Abertura** = `chamado.data` (convertida para o horário local).
- **1ª resposta** = primeira ocorrência de um técnico, ignorando as automáticas. TMPR em tempo corrido e em **horas úteis**.
- **Encerramento** = última mensagem de sistema "Chamado encerrado [com sucesso]" (status Encerrado) ou a última ocorrência (Cancelado/Não solucionado). Chamados em aberto ficam sem data (`sk = -1`).
- **Técnico** = usuário que já registrou ocorrência em chamado de outra pessoa, ou com perfil Administrador/Operador.
- **Atendente** do chamado = técnico que o encerrou (senão, o último técnico que atuou).
- **Nível**: N2 = perfil Administrador/Operador no sistema; N1 = demais técnicos.
- **TMA** em tempo corrido e em **horas úteis** (07h–18h, seg–sex, sem feriados).
- **Meta de SLA em minutos úteis** (`sla_meta_util_min`): metas de 24 h ou mais viram dias úteis de 11 h
  ("3 dias" = 3 × 660 = 1.980 min úteis); metas menores já são horas de expediente. Assim o tempo e a meta
  ficam sempre na mesma unidade.
- **flag_sla_ok** (SLA de solução) = tempo de atendimento em horas úteis ≤ meta em minutos úteis.
- **flag_sla_resposta_ok** (SLA de 1ª resposta) = TMPR em horas úteis ≤ meta em minutos úteis. Calculado porque
  várias metas da origem só são viáveis como tempo de resposta (ex.: "Formatação de computador" = 25 min).
- `ETL_SLA_BASE=corrido` troca as três medidas para tempo de relógio contra a meta original.
- **flag_reaberto** = houve atendimento real entre o 1º e o último encerramento, ou um pedido de reabertura
  depois do 1º encerramento. Dois encerramentos seguidos sem nada no meio (clique duplo) e notas
  registradas depois do encerramento sem reabrir o chamado não contam.
- **flag_fcr** = encerrado por 1 técnico, sem reabertura e sem troca de área.
- As flags valem só para chamados **Encerrados**; nos demais ficam nulas, então a média no BI já dá o percentual sobre os encerrados.
- **TMA e TMPR** são calculados sobre a mesma base (chamados encerrados). Como poucos casos muito longos puxam
  a média (ex.: 2022), o relatório de validação mostra também a mediana.

## Dificuldades e soluções

| Dificuldade | Solução |
|---|---|
| Não havia servidor MySQL disponível em todas as máquinas | Leitor próprio do dump (`dump_parser.py`); MySQL continua como opção |
| Horários 3 h adiantados: o mysqldump exporta `TIMESTAMP` em UTC | Conversão para America/Sao_Paulo (com horário de verão até 2019) |
| A busca por "test" pegava textos reais ("testado", "testes") | Regra exata: descrição igual a "teste", "teste 2", "chamado de teste"… |
| Não existem campos de 1ª resposta, encerramento ou reabertura | Derivados da sequência de ocorrências |
| Ocorrências automáticas de edição distorciam os tempos | Classificadas como auditoria e ignoradas nos cálculos |
| SLAs curtos (5 min, 1 h) medidos em tempo corrido viram 0% | SLA medido em horas úteis, com feriados nacionais |
| Meta "N dias" está em tempo de relógio, mas o tempo era medido em minutos úteis (inflava o %SLA) | Meta convertida para dias úteis de 11 h (`sla_meta_util_min`) |
| A busca por "encerrad" pegava frases como "o chamado pode ser encerrado" | Encerramento = só a mensagem exata do sistema |
| Cliques duplos em "encerrar" e notas pós-encerramento contavam como reabertura | Reabertura exige atendimento entre dois encerramentos ou pedido explícito |
| Calendário acadêmico não está no banco | Arquivo seed `calendario_academico.csv` (datas aproximadas; ajustar com o calendário oficial da UFES) |

## Revisão das regras (pós-Entrega 2)

| Item | Antes | Depois |
|---|---|---|
| Meta de SLA | minutos de relógio comparados a minutos úteis | meta convertida para minutos úteis (mesma unidade do tempo) |
| % SLA de solução | 70,9% | **63,3%** (59,8% em tempo corrido) |
| % SLA de 1ª resposta | — | **85,8%** (nova medida `flag_sla_resposta_ok`) |
| Encerramento | qualquer texto com "encerrad" | mensagem exata do sistema |
| Reabertura | 139 chamados (2,3%) | **104 chamados (1,7%)** |
| FCR | 72,3% | 72,5% (efeito da nova regra de reabertura) |
| TMPR | só tempo corrido, sobre todos os chamados (39,8 h) | corrido e útil, só encerrados: **38,0 h / 12,2 h úteis**; mediana 71 min |
| Validação | 24 verificações; contagem staging − removidos calculada dos próprios dados (sempre passava) | 33 verificações; reconciliação por ID contra os chamados declarados como removidos (24 de teste + 21 duplicados) e checagens de coerência das flags e tempos |
