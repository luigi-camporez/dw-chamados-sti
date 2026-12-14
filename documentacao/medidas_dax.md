# Medidas DAX do modelo

Todas ficam na tabela **Atendimentos** do Power BI, agrupadas em pastas. As flags de KPI são nulas fora dos chamados encerrados, então a média já dá o percentual sobre os encerrados.

## Chamados
*Volume* · formato `#,##0`

Número de chamados abertos (após a remoção de testes e duplicados).

```dax
Chamados =
COUNTROWS ( Atendimentos )
```

## Chamados Encerrados
*Volume* · formato `#,##0`

Chamados com situação Encerrado.

```dax
Chamados Encerrados =
CALCULATE ( [Chamados], 'Status'[Situação] = "Encerrado" )
```

## Chamados em Aberto
*Volume* · formato `#,##0`

Chamados ainda sem encerramento.

```dax
Chamados em Aberto =
CALCULATE ( [Chamados], 'Status'[Situação] = "Em aberto" )
```

## Chamados Reabertos
*Volume* · formato `#,##0`

Chamados encerrados que tiveram reabertura.

```dax
Chamados Reabertos =
SUM ( Atendimentos[flag_reaberto] )
```

## Dias Úteis no Período
*Volume* · formato `#,##0`

Dias úteis do calendário dentro do período coberto pelos dados.

```dax
Dias Úteis no Período =
VAR _ini = CALCULATE ( MIN ( Atendimentos[Abertura] ), REMOVEFILTERS () )
VAR _fim = CALCULATE ( MAX ( Atendimentos[Abertura] ), REMOVEFILTERS () )
RETURN
    COUNTROWS (
        FILTER (
            Tempo,
            Tempo[Dia Útil] = 1
                && Tempo[Data] >= DATE ( YEAR ( _ini ), MONTH ( _ini ), DAY ( _ini ) )
                && Tempo[Data] <= DATE ( YEAR ( _fim ), MONTH ( _fim ), DAY ( _fim ) )
        )
    )
```

## Chamados por Dia Útil
*Volume* · formato `#,##0.00`

Média de chamados abertos em dia útil, por dia útil. Conta só os chamados abertos em dia útil, como a consulta SQL do DW (`consultas_kpi.sql`); os poucos abertos em fim de semana ou feriado ficam de fora.

```dax
Chamados por Dia Útil =
DIVIDE ( CALCULATE ( [Chamados], Tempo[Dia Útil] = 1 ), [Dias Úteis no Período] )
```

## Variação % vs Ano Anterior
*Volume* · formato `+0.0%;-0.0%;0.0%`

Variação do volume em relação ao ano anterior.

```dax
Variação % vs Ano Anterior =
VAR _ano = SELECTEDVALUE ( Tempo[Ano] )
VAR _anterior = CALCULATE ( [Chamados], REMOVEFILTERS ( Tempo ), Tempo[Ano] = _ano - 1 )
RETURN
    IF ( NOT ISBLANK ( _ano ) && _anterior > 0, DIVIDE ( [Chamados] - _anterior, _anterior ) )
```

## % SLA Solução
*KPIs* · formato `0.0%`

Encerrados dentro da meta de SLA do problema (tempo e meta em horas úteis) ÷ encerrados.

```dax
% SLA Solução =
AVERAGE ( Atendimentos[flag_sla_ok] )
```

## % 1ª Resposta na Meta
*KPIs* · formato `0.0%`

Encerrados cuja 1ª resposta ocorreu dentro da meta do problema ÷ encerrados (indicador complementar).

```dax
% 1ª Resposta na Meta =
AVERAGE ( Atendimentos[flag_sla_resposta_ok] )
```

## FCR
*KPIs* · formato `0.0%`

Resolução no 1º contato: encerrados por 1 técnico, sem reabertura e sem troca de área ÷ encerrados.

```dax
FCR =
AVERAGE ( Atendimentos[flag_fcr] )
```

## % Reabertura
*KPIs* · formato `0.0%`

Reabertos ÷ encerrados.

```dax
% Reabertura =
AVERAGE ( Atendimentos[flag_reaberto] )
```

## % Solução Informada
*KPIs* · formato `0.0%`

Chamados com texto de solução preenchido.

```dax
% Solução Informada =
AVERAGE ( Atendimentos[flag_solucao_informada] )
```

## TMA Útil (h)
*Tempos* · formato `#,##0.0`

Tempo médio de atendimento em horas úteis (07h–18h, dias úteis), só encerrados.

```dax
TMA Útil (h) =
DIVIDE ( CALCULATE ( AVERAGE ( Atendimentos[tempo_atendimento_util_min] ), 'Status'[Situação] = "Encerrado" ), 60 )
```

## TMA Útil Mediana (h)
*Tempos* · formato `#,##0.0`

Mediana do tempo de atendimento em horas úteis, só encerrados.

```dax
TMA Útil Mediana (h) =
DIVIDE ( CALCULATE ( MEDIAN ( Atendimentos[tempo_atendimento_util_min] ), 'Status'[Situação] = "Encerrado" ), 60 )
```

## TMA Corrido (h)
*Tempos* · formato `#,##0.0`

Tempo médio de atendimento em horas corridas, só encerrados.

```dax
TMA Corrido (h) =
DIVIDE ( CALCULATE ( AVERAGE ( Atendimentos[tempo_atendimento_min] ), 'Status'[Situação] = "Encerrado" ), 60 )
```

## TMPR Útil (h)
*Tempos* · formato `#,##0.0`

Tempo médio até a 1ª resposta em horas úteis, só encerrados.

```dax
TMPR Útil (h) =
DIVIDE ( CALCULATE ( AVERAGE ( Atendimentos[tempo_1a_resposta_util_min] ), 'Status'[Situação] = "Encerrado" ), 60 )
```

## TMPR Mediana (min)
*Tempos* · formato `#,##0`

Mediana do tempo até a 1ª resposta, em minutos corridos, só encerrados.

```dax
TMPR Mediana (min) =
CALCULATE ( MEDIAN ( Atendimentos[tempo_1a_resposta_min] ), 'Status'[Situação] = "Encerrado" )
```

## Interações por Chamado
*Tempos* · formato `#,##0.0`

Média de ocorrências registradas por chamado.

```dax
Interações por Chamado =
AVERAGE ( Atendimentos[qtd_interacoes] )
```

## Prédio Selecionado
*Mapa* · texto

Nome do prédio em foco; aparece na dica de ferramenta do mapa.

```dax
Prédio Selecionado =
SELECTEDVALUE ( Local[Prédio], "Vários prédios" )
```

## Posição X no Mapa
*Mapa* · formato `0`

Posição horizontal da bolha sobre a imagem do campus. Fica em branco quando o prédio não tem chamados no filtro atual, para a bolha sumir do mapa.

```dax
Posição X no Mapa =
IF ( NOT ISBLANK ( [Chamados] ), MAX ( Local[Mapa X] ) )
```

## Posição Y no Mapa
*Mapa* · formato `0`

Posição vertical da bolha (origem embaixo, como o eixo do gráfico de dispersão).

```dax
Posição Y no Mapa =
IF ( NOT ISBLANK ( [Chamados] ), MAX ( Local[Mapa Y] ) )
```

## Chamados sem Posição no Mapa
*Mapa* · formato `#,##0`

Chamados de prédios que não têm posição conhecida e por isso ficam fora do mapa.

```dax
Chamados sem Posição no Mapa =
CALCULATE ( [Chamados], Local[Área do Campus] = "Sem posição no mapa" ) + 0
```
