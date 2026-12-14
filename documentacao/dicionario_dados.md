# Dicionário de dados — Data Warehouse e modelo do Power BI

Esquema estrela: 1 fato (`fato_atendimento`, grão = 1 chamado) e 6 dimensões. Cada tabela do DW (SQLite) vira uma tabela no modelo do Power BI com nome amigável. Colunas marcadas como ocultas são chaves ou campos usados só pelas medidas.

| Tabela no DW | Tabela no Power BI | Linhas | Conteúdo |
|---|---|---:|---|
| `dim_tempo` | Tempo | 3.653 | Dimensão Tempo com feriados nacionais e calendário acadêmico (papéis: abertura, 1ª resposta, encerramento). |
| `dim_categoria` | Categoria | 32 | Dimensão Categoria: Área › Problema, prioridade e meta de SLA. |
| `dim_local` | Local | 27 | Dimensão Local: Campus › Prédio, com a posição de cada prédio no mapa do campus. |
| `dim_solicitante` | Solicitante | 774 | Dimensão Solicitante: Centro › Setor › Usuário. |
| `dim_atendente` | Atendente | 31 | Dimensão Atendente: Nível › Técnico. |
| `dim_status` | Status | 10 | Dimensão Status e situação do chamado. |
| `fato_atendimento` | Atendimentos | 6.173 | Fato: 1 linha por chamado (grão). Origem: data_warehouse/export/fato_atendimento.csv. |

## Relacionamentos

| Coluna da fato | Dimensão | Ativo |
|---|---|---|
| `sk_data_abertura` | Tempo (`sk_tempo`) | sim |
| `sk_data_1a_resposta` | Tempo (`sk_tempo`) | não (usar USERELATIONSHIP) |
| `sk_data_encerramento` | Tempo (`sk_tempo`) | não (usar USERELATIONSHIP) |
| `sk_categoria` | Categoria (`sk_categoria`) | sim |
| `sk_local` | Local (`sk_local`) | sim |
| `sk_solicitante` | Solicitante (`sk_solicitante`) | sim |
| `sk_atendente` | Atendente (`sk_atendente`) | sim |
| `sk_status` | Status (`sk_status`) | sim |

## Tempo (`dim_tempo`)

| Coluna no Power BI | Coluna no DW | Tipo | Oculta |
|---|---|---|---|
| sk_tempo | `sk_tempo` | int64 | sim |
| Data | `data` | dateTime |  |
| Ano | `ano` | int64 |  |
| Semestre | `semestre` | int64 |  |
| Trimestre | `trimestre` | int64 |  |
| Mês Nº | `mes` | int64 | sim |
| Mês | `nome_mes` | string |  |
| Ano-Mês | `ano_mes` | string |  |
| Dia | `dia` | int64 |  |
| Dia da Semana Nº | `dia_semana` | int64 | sim |
| Dia da Semana | `nome_dia_semana` | string |  |
| Fim de Semana | `fim_de_semana` | int64 |  |
| Feriado? | `flag_feriado` | int64 |  |
| Feriado | `feriado` | string |  |
| Dia Útil | `dia_util` | int64 |  |
| Período Acadêmico | `periodo_academico` | string |  |

Hierarquias: **Calendário** (Ano › Mês)

## Categoria (`dim_categoria`)

| Coluna no Power BI | Coluna no DW | Tipo | Oculta |
|---|---|---|---|
| sk_categoria | `sk_categoria` | int64 | sim |
| ID Problema | `id_problema` | int64 | sim |
| Problema | `problema` | string |  |
| Área | `area` | string |  |
| Prioridade | `prioridade` | string |  |
| Meta SLA (min) | `sla_minutos` | int64 |  |
| Meta SLA | `sla_descricao` | string |  |

Hierarquias: **Área › Problema** (Área › Problema)

## Local (`dim_local`)

| Coluna no Power BI | Coluna no DW | Tipo | Oculta |
|---|---|---|---|
| sk_local | `sk_local` | int64 | sim |
| ID Prédio | `id_predio` | int64 | sim |
| Campus | `campus` | string |  |
| Prédio | `predio` | string |  |
| Latitude | `latitude` | double (categoria Latitude) |  |
| Longitude | `longitude` | double (categoria Longitude) |  |
| Área do Campus | `area_campus` | string: Sede, Área Experimental de Rive ou Sem posição no mapa |  |
| Fonte da Posição | `fonte_posicao` | string | sim |
| Mapa X | `mapa_x` | double: pixel horizontal na imagem do mapa (0 a 1608) | sim |
| Mapa Y | `mapa_y` | double: pixel vertical na imagem do mapa (0 a 1200, origem embaixo) | sim |

Hierarquias: **Campus › Prédio** (Campus › Prédio)

A posição vem de `dados/complementares/predios_ufes_alegre.csv` (fonte complementar). 20 dos 26 prédios têm posição; os outros 6 (CREAD, LTA, Nedtec, Guarita Polícia Militar, NEBES e Almoxarifado de Reagentes Controlados) não aparecem no mapa oficial do campus nem no OpenStreetMap e ficam como "Sem posição no mapa". Hovet e Planta Piloto ficam na Área Experimental de Rive, a cerca de 5 km da sede, e aparecem num quadro à parte, fora de escala.

## Solicitante (`dim_solicitante`)

| Coluna no Power BI | Coluna no DW | Tipo | Oculta |
|---|---|---|---|
| sk_solicitante | `sk_solicitante` | int64 | sim |
| ID Usuário | `id_usuario` | int64 | sim |
| Usuário | `usuario` | string |  |
| Perfil do Usuário | `perfil_usuario` | string |  |
| ID Setor | `id_setor` | int64 | sim |
| Setor | `setor` | string |  |
| Centro | `centro` | string |  |

Hierarquias: **Centro › Setor › Usuário** (Centro › Setor › Usuário)

## Atendente (`dim_atendente`)

| Coluna no Power BI | Coluna no DW | Tipo | Oculta |
|---|---|---|---|
| sk_atendente | `sk_atendente` | int64 | sim |
| ID Técnico | `id_usuario` | int64 | sim |
| Técnico | `tecnico` | string |  |
| Perfil no Sistema | `perfil_sistema` | string |  |
| Nível | `nivel` | string |  |

Hierarquias: **Nível › Técnico** (Nível › Técnico)

## Status (`dim_status`)

| Coluna no Power BI | Coluna no DW | Tipo | Oculta |
|---|---|---|---|
| sk_status | `sk_status` | int64 | sim |
| ID Status | `id_status` | int64 | sim |
| Status | `status` | string |  |
| Situação | `situacao` | string |  |
| Status Final | `flag_final` | int64 | sim |

## Atendimentos (`fato_atendimento`)

| Coluna no Power BI | Coluna no DW | Tipo | Oculta |
|---|---|---|---|
| ID Chamado | `id_chamado` | int64 |  |
| sk_data_abertura | `sk_data_abertura` | int64 | sim |
| sk_data_1a_resposta | `sk_data_1a_resposta` | int64 | sim |
| sk_data_encerramento | `sk_data_encerramento` | int64 | sim |
| sk_categoria | `sk_categoria` | int64 | sim |
| sk_local | `sk_local` | int64 | sim |
| sk_solicitante | `sk_solicitante` | int64 | sim |
| sk_atendente | `sk_atendente` | int64 | sim |
| sk_status | `sk_status` | int64 | sim |
| Abertura | `dt_abertura` | dateTime |  |
| 1ª Resposta | `dt_1a_resposta` | dateTime |  |
| Encerramento | `dt_encerramento` | dateTime |  |
| Hora de Abertura | `hora_abertura` | int64 |  |
| qtd_chamados | `qtd_chamados` | int64 | sim |
| qtd_interacoes | `qtd_interacoes` | int64 | sim |
| qtd_tecnicos | `qtd_tecnicos` | int64 | sim |
| tempo_1a_resposta_min | `tempo_1a_resposta_min` | double | sim |
| tempo_1a_resposta_util_min | `tempo_1a_resposta_util_min` | double | sim |
| tempo_atendimento_min | `tempo_atendimento_min` | double | sim |
| tempo_atendimento_util_min | `tempo_atendimento_util_min` | double | sim |
| sla_meta_min | `sla_meta_min` | double | sim |
| sla_meta_util_min | `sla_meta_util_min` | double | sim |
| flag_sla_ok | `flag_sla_ok` | int64 | sim |
| flag_sla_resposta_ok | `flag_sla_resposta_ok` | int64 | sim |
| flag_reaberto | `flag_reaberto` | int64 | sim |
| flag_fcr | `flag_fcr` | int64 | sim |
| flag_solucao_informada | `flag_solucao_informada` | int64 | sim |
