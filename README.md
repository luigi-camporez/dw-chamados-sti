# DW & BI — Chamados de Suporte Técnico da STI/UFES (campus de Alegre)

Projeto da disciplina **COM11075 – Tópicos Especiais em Banco de Dados II** (UFES/CCENS, Prof. Antonio Almeida de Barros Junior).
Dupla: **Arthur Fiorini** e **Luigi Camporez**.

Transformamos o histórico do sistema de chamados de TI da STI/UFES em Alegre (2017–2026) em um Data Warehouse e em dashboards no Power BI. Com eles, a equipe de suporte acompanha os prazos (SLA), a eficiência do atendimento e a demanda ao longo do calendário acadêmico.

---

## Objetivos

- Tirar os dados do banco transacional (OLTP) e organizá-los num modelo analítico.
- Medir se os prazos (SLA) estão sendo cumpridos, por área, problema, técnico e período.
- Medir a eficiência e a qualidade do atendimento: tempos, resolução no 1º contato e reabertura.
- Entender a demanda ao longo do ano e entre período letivo e recesso, para planejar a equipe.

## Bases de dados utilizadas

| Base | Origem | Período | Volume | Formato |
|---|---|---|---|---|
| Sistema de chamados (helpdesk) da STI/UFES, campus de Alegre | Dump do banco MySQL transacional (base institucional, aprovada pelo professor) | mar/2017 – set/2026 | 9 tabelas: 6.218 chamados, 18.689 ocorrências, 627 usuários, 43 setores, 26 prédios, 31 problemas, 5 áreas, 21 SLAs, 9 status | `.sql` (mysqldump) |
| Feriados nacionais | Calculados pelas Leis 662/1949, 6.802/1980 e 14.759/2023 (fixos + móveis pela Páscoa) | 2017–2026 | 123 datas | gerado pelo ETL (`dados/complementares/feriados.csv`) |
| Calendário acadêmico da UFES | Períodos letivos, recesso, suspensão na pandemia e ensino remoto | 2017–2026 | 22 períodos | `dados/complementares/calendario_academico.csv` (datas aproximadas) |
| Posição dos prédios do campus | Mapa do Campus Alegre publicado pela UFES (Google My Maps), conferido com o OpenStreetMap | situação atual | 20 prédios com latitude e longitude | `dados/complementares/predios_ufes_alegre.csv` |
| Mapa-base do campus | OpenStreetMap (© colaboradores do OpenStreetMap, ODbL) | situação atual | contorno de 56 prédios, vias e área do campus | `dados/complementares/osm_campus_alegre.txt` |

## Arquitetura da solução

```
 Dump MySQL ──► Extração ──► Staging ──► Transformação ──► Data Warehouse ──► Power BI
 (helpdesk)    (Python)     (cópia fiel)  (Python/pandas)   (SQLite, estrela)   (8 páginas)
                                ▲                               │
 Feriados + calendário ─────────┤                               └─► CSVs (data_warehouse/export)
 Posição dos prédios ───────────┘   OpenStreetMap ──► imagem do mapa do campus ──► Power BI
```

- **ETL em Python** (`etl/`): lê o dump (ou o MySQL), grava o staging, limpa e integra os dados, monta o esquema estrela e valida a carga com 35 verificações SQL. É reexecutável: cada execução recria o DW.
- **Data Warehouse** (`data_warehouse/`): esquema estrela com 1 fato (`fato_atendimento`, grão = 1 chamado) e 6 dimensões (Tempo, Categoria, Local, Solicitante, Atendente, Status). A dimensão Tempo é usada em 3 papéis: abertura, 1ª resposta e encerramento.
- **Power BI** (`dashboards/`): projeto `.pbip` que importa os CSVs exportados pelo ETL, com relacionamentos, hierarquias, 22 medidas DAX, 8 páginas e uma página de dica de ferramenta.

Mudança em relação à arquitetura da Entrega 1: o Power BI lê os CSVs exportados pelo ETL em vez de conectar direto no banco. Assim, o relatório abre em qualquer máquina sem driver de banco. O DW em SQLite continua sendo a fonte desses arquivos.

## KPIs e perguntas analíticas

| KPI | Definição | Resultado (base completa) |
|---|---|---:|
| Volume | Nº de chamados por período e categoria | 6.173 |
| % SLA | Encerrados dentro da meta do problema (tempo e meta em horas úteis) ÷ encerrados | 63,3% |
| TMA | Tempo médio de atendimento (encerramento − abertura), em horas úteis | 94,8 h (mediana 4,8 h) |
| TMPR | Tempo até a 1ª resposta | mediana 71 min |
| FCR | Encerrados por 1 técnico, sem reabertura e sem troca de área ÷ encerrados | 72,5% |
| Reabertura | Reabertos ÷ encerrados | 1,7% |

| Dashboard (página) | Pergunta de negócio |
|---|---|
| 1. Visão Geral do Suporte | O suporte está cumprindo os prazos e como a demanda evolui? |
| 2. Demanda e Sazonalidade | Quando a demanda acontece e quanto o calendário acadêmico pesa nela? |
| 3. Prazos e SLA | Onde e quando os prazos de atendimento não são cumpridos? |
| 4. Equipe de Atendimento | Como a carga de trabalho e o desempenho se distribuem entre os técnicos? |
| 5. Solicitantes e Locais | Quais centros, setores e prédios geram mais demanda e como são atendidos? |
| 6. Mapa do Campus | Onde no campus se concentram a demanda e os atrasos? |
| 7. Qualidade da Solução | Os problemas são resolvidos de primeira, sem voltar a abrir? |
| 8. Principais Resultados | O que os dados mostram e o que fazer com isso? |

Todas as páginas têm segmentações (ano, área, centro, nível, prioridade ou período acadêmico), cruzamento entre os visuais ao clicar e hierarquias para mudar o nível de agregação (Ano › Mês, Área › Problema, Centro › Setor › Usuário, Nível › Técnico). A página 6 faz a análise geográfica: cada prédio é uma bolha sobre o mapa do campus, com tamanho pelo volume e cor pelo % dentro do SLA, e responde aos filtros.

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Fonte | MySQL 8 (dump `.sql`) |
| ETL | Python 3.12, pandas, SQLAlchemy, PyMySQL |
| Data Warehouse | SQLite (padrão) ou MySQL |
| BI | Power BI Desktop: projeto `.pbip` (relatório em PBIR, modelo em TMDL) |
| Mapa do campus | OpenStreetMap (geometria), matplotlib (imagem de fundo) e gráfico de dispersão do Power BI |
| Versionamento | Git e GitHub |

## Estrutura das pastas

```
dw-chamados-sti/
├── README.md
├── dados/
│   ├── brutos/                 dump do sistema de chamados (fonte original)
│   └── complementares/         feriados, calendário acadêmico, posição dos prédios e mapa-base (fontes integradas)
├── etl/
│   ├── run_etl.py              orquestrador: extração → transformação → carga → validação
│   ├── config.py               caminhos, fonte, destino e regras de negócio
│   ├── requirements.txt
│   ├── gerar_mapa_campus.py    gera a imagem de fundo do mapa (só se o enquadramento mudar)
│   ├── etl/                    módulos de cada etapa (extract, transform, load, validate…)
│   └── logs/                   log de cada execução (gerado)
├── data_warehouse/
│   ├── sql/ddl_dw.sql          criação do esquema estrela
│   ├── sql/consultas_kpi.sql   consultas de demonstração dos KPIs
│   ├── dw_chamados.db          Data Warehouse carregado (SQLite)
│   ├── export/                 tabelas da estrela em CSV (fonte do Power BI)
│   └── staging/                cópia fiel das tabelas extraídas (gerado)
├── dashboards/
│   ├── Chamados_STI.pbip       abra este arquivo no Power BI Desktop
│   ├── Chamados_STI.Report/    relatório (8 páginas + página de dica) e imagem do mapa
│   ├── Chamados_STI.SemanticModel/  modelo (tabelas, relações, medidas)
│   └── README.md               como abrir e conferir os dashboards
├── documentacao/
│   ├── dicionario_dados.md     tabelas, colunas e relacionamentos
│   ├── medidas_dax.md          as 22 medidas do Power BI com a fórmula
│   ├── etl_regras_e_transformacoes.md   regras de negócio, transformações e dificuldades
│   ├── antes_depois.md         exemplos de dados antes e depois do ETL
│   ├── registro_transformacoes.md       registro da última execução
│   └── relatorio_validacao_carga.md     as 35 verificações da última carga
├── apresentacoes/              slides das Entregas 1 e 2 e roteiro da Entrega 3
└── referencias/referencias.md  fontes consultadas
```

## Entregas

| Entrega | O que foi entregue | Onde está |
|---|---|---|
| 1 — Planejamento | Tema, bases, qualidade dos dados, KPIs, modelo estrela e arquitetura | [`apresentacoes/Entrega1_DW_BI_Chamados_STI_UFES.pdf`](apresentacoes/Entrega1_DW_BI_Chamados_STI_UFES.pdf) |
| 2 — DW e ETL | Data Warehouse implementado, processo de ETL, transformações e validação da carga | [`apresentacoes/Entrega2_DW_Chamados_STI_UFES.pdf`](apresentacoes/Entrega2_DW_Chamados_STI_UFES.pdf), [`etl/`](etl/), [`data_warehouse/`](data_warehouse/), [`documentacao/`](documentacao/) |
| 3 — Dashboards | Arquitetura final, DW carregado, 8 dashboards com filtros e interação, mapa do campus e análise dos resultados | [`dashboards/Chamados_STI.pbip`](dashboards/Chamados_STI.pbip) e [`apresentacoes/roteiro_entrega3.md`](apresentacoes/roteiro_entrega3.md) |

## Como executar

**1. Rodar o ETL** (Python 3.10 ou mais recente):

```bash
cd etl
python -m pip install -r requirements.txt
python run_etl.py
```

O ETL lê `dados/brutos/dump-helpdesk-202609181736.sql`, recria `data_warehouse/dw_chamados.db`, exporta os CSVs para `data_warehouse/export/` e termina com "validação APROVADA" (cerca de 2 segundos). Outras opções (ler do MySQL ou gravar o DW no MySQL) estão em [`etl/README.md`](etl/README.md).

**2. Abrir os dashboards:** abra `dashboards/Chamados_STI.pbip` no Power BI Desktop e aponte o parâmetro `PastaDados` para a pasta `data_warehouse\export\` da sua máquina. O passo a passo está em [`dashboards/README.md`](dashboards/README.md).

**3. (Opcional) Gerar de novo a imagem do mapa do campus.** Ela já vem pronta no projeto. Só é preciso gerar outra se o enquadramento do mapa mudar: `python -m pip install matplotlib` e, dentro de `etl/`, `python gerar_mapa_campus.py`.
