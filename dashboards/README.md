# Dashboards — Power BI

Projeto do Power BI (`.pbip`) com o modelo semântico e as 8 páginas da Etapa 3, mais uma página oculta usada como dica de ferramenta no mapa. Os dados vêm dos CSVs que o ETL exporta para `data_warehouse/export/`.

| Pasta / arquivo | Conteúdo |
|---|---|
| `Chamados_STI.pbip` | Arquivo para abrir no Power BI Desktop |
| `Chamados_STI.SemanticModel/` | Modelo em TMDL: 7 tabelas, 8 relacionamentos (2 inativos), 4 hierarquias, 22 medidas DAX |
| `Chamados_STI.Report/` | Relatório em PBIR: tema, imagem do mapa do campus, 8 páginas + 1 página de dica e 87 visuais |

## Como abrir

1. **Rode o ETL antes**, para gerar os CSVs (`cd etl` e `python run_etl.py`).
2. **Abra `Chamados_STI.pbip`** no Power BI Desktop (versão de 2025 ou mais recente).
3. **Aponte a pasta dos dados.** Em *Página Inicial › Transformar dados › Editar parâmetros*, mude `PastaDados` para o caminho completo da pasta `data_warehouse\export\` na sua máquina, **terminando com `\`**. Exemplo:
   `C:\Users\voce\Documents\dw-chamados-sti\data_warehouse\export\`
4. **Clique em Aplicar alterações** (ou em *Atualizar*). As 7 tabelas são carregadas e os visuais aparecem.
5. Para salvar, use *Arquivo › Salvar*. O projeto continua no formato `.pbip`. Para gerar um arquivo único, use *Arquivo › Salvar como* e escolha `.pbix`.

O projeto vem sem dados salvos (só a definição), por isso o passo 4 é obrigatório na primeira vez.

## Se der erro ao abrir

| Mensagem ou sintoma | O que fazer |
|---|---|
| Aviso sobre recurso em versão prévia (PBIR, TMDL ou projeto) | Em *Arquivo › Opções e configurações › Opções › Recursos de visualização*, marque "Salvar projetos do Power BI (.pbip)", "Armazenar o modelo semântico usando o formato TMDL" e "Armazenar relatórios usando o formato de metadados aprimorado (PBIR)". Reinicie o Power BI e abra de novo. |
| "Não foi possível encontrar o arquivo" / `DataSource.NotFound` | O parâmetro `PastaDados` aponta para outra pasta. Refaça o passo 3, sem esquecer o `\` no final. |
| Visual com "X" ou "Não é possível exibir" | Anote a página e o visual e a mensagem de "Ver detalhes"; o restante do relatório continua funcionando. |
| Números diferentes da tabela abaixo | Confira se o ETL rodou com "validação APROVADA" e clique em *Atualizar*. |
| Mapa só com as bolhas, sem o desenho do campus | Selecione o mapa › *Formatar visual* › *Área de plotagem* › *Imagem*: escolha `MapaCampusAlegre.png` (fica em `Chamados_STI.Report/StaticResources/RegisteredResources/`) e o ajuste *Ajustar*. |
| Bolhas fora dos prédios | No mapa, os eixos X e Y precisam ir de 0 a 1608 e de 0 a 1200 (*Formatar visual* › *Eixo X* / *Eixo Y* › *Intervalo*). |
| Ao passar o mouse aparece a dica padrão (com Posição X/Y) | Selecione o mapa › *Formatar visual* › *Geral* › *Dicas de ferramenta* › *Tipo*: Página do relatório › *Página*: Detalhe do Prédio (dica). |
| Bolhas todas da mesma cor | Selecione o mapa › *Formatar visual* › *Marcadores* › *Cor* › *fx*: gradiente pelo campo "% SLA Solução", de 45% (#D9692B) a 60% (#E2A46C) a 75% (#0F7A6B). |

## Conferência dos números

Sem nenhum filtro aplicado, os visuais devem mostrar (mesmos valores calculados em SQL no DW, `etl/logs/validacao_*.md`):

| Página | O que conferir | Valor esperado |
|---|---|---|
| 1. Visão Geral | Cartões: chamados, % SLA, FCR, reabertura, TMA útil mediano, 1ª resposta mediana | 6.173 · 63,3% · 72,5% · 1,7% · 4,8 h · 71 min |
| 1. Visão Geral | Chamados em 2020 (pandemia) e em 2022 | 204 e 889 |
| 2. Demanda | Chamados por dia útil: letivo, recesso, ensino remoto, suspensão | 3,24 · 2,11 · 1,46 · 0,44 |
| 2. Demanda | Hora com mais chamados | 9h (878) |
| 3. Prazos e SLA | % 1ª resposta na meta e TMA útil médio | 85,8% · 94,8 h |
| 3. Prazos e SLA | % no SLA de Rede e de Impressoras | 45,3% e 82,3% |
| 4. Equipe | Encerrados por N1 e por N2 | 4.063 e 1.953 |
| 5. Solicitantes | Chamados de CCENS, CCAE e CASES | 2.314 · 2.074 · 1.785 |
| 5. Solicitantes | Prédio com mais chamados | Prédio Central (1.342) |
| 6. Mapa do Campus | Bolhas no mapa | 20 prédios: 18 na sede e 2 no quadro de Rive |
| 6. Mapa do Campus | Cartão "Chamados fora do mapa" | 63 |
| 6. Mapa do Campus | Dica do Departamental II (passar o mouse) | 831 chamados · 55,9% no SLA · 9,4 h · 1,7% |
| 7. Qualidade | Reabertos, interações por chamado, solução registrada | 103 · 3,0 · 97,3% |

## Como o mapa funciona

O mapa é um gráfico de dispersão nativo do Power BI com a imagem do campus como fundo da área de plotagem, então funciona sem internet e sem visual personalizado. Cada prédio tem uma posição em pixels da imagem (`Local[Mapa X]` e `Local[Mapa Y]`, calculadas pelo ETL a partir da latitude e longitude), e os eixos vão de 0 a 1608 e de 0 a 1200, o tamanho da imagem. Assim cada bolha cai sobre o prédio desenhado. A dica de ferramenta é a página oculta "Detalhe do Prédio (dica)". Latitude e longitude também estão no modelo (colunas com categoria de dados Latitude/Longitude), caso queiram trocar por um visual Azure Maps, que precisa de internet.

## As páginas

| Página | Pergunta de negócio | Visuais | Segmentações |
|---|---|---|---|
| 1. Visão Geral do Suporte | O suporte está cumprindo os prazos e como a demanda evolui? | 6 cartões de KPI; chamados e % SLA por ano; chamados por área; situação | Ano, Área, Centro |
| 2. Demanda e Sazonalidade | Quando a demanda acontece e quanto o calendário acadêmico pesa nela? | Série mensal 2017–2026; chamados por dia útil por período acadêmico; por mês do ano; por hora; por dia da semana | Ano, Período, Área |
| 3. Prazos e SLA | Onde e quando os prazos não são cumpridos? | 4 cartões; % SLA por área; evolução do SLA; matriz Área › Problema | Ano, Prioridade, Centro |
| 4. Equipe de Atendimento | Como a carga e o desempenho se distribuem entre os técnicos? | Encerrados por ano e nível; dispersão volume × tempo por técnico; tabela por técnico | Ano, Nível, Área |
| 5. Solicitantes e Locais | Quais centros, setores e prédios geram mais demanda? | Chamados por centro, por prédio e por setor; matriz Centro › Setor | Ano, Área |
| 6. Mapa do Campus | Onde no campus se concentram a demanda e os atrasos? | Mapa do campus com uma bolha por prédio (tamanho = chamados, cor = % no SLA) e dica de ferramenta com os KPIs do prédio; tabela por prédio; chamados fora do mapa | Ano, Área, Centro |
| 7. Qualidade da Solução | Os problemas são resolvidos de primeira? | 5 cartões; FCR e reabertura por ano; FCR e reabertura por área | Ano, Área, Nível |
| 8. Principais Resultados | O que os dados mostram e o que fazer com isso? | Seis achados com números | — |

Clicar numa barra, ponto ou bolha filtra os outros visuais da página. No mapa, passar o mouse sobre um prédio abre a dica com chamados, % no SLA, TMA útil e reabertura daquele prédio. Nas matrizes, o "+" expande a área ou o centro para ver os problemas ou setores. A medida e a fórmula de cada KPI estão em [`../documentacao/medidas_dax.md`](../documentacao/medidas_dax.md).
