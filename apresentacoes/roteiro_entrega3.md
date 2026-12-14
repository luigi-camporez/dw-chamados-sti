# Roteiro da Entrega 3 — apresentação no Power BI

Apresentação de cerca de 13 minutos, feita direto no Power BI Desktop com `dashboards/Chamados_STI.pbip` aberto e atualizado. Em cada página: **Ação** é o que fazer na tela, **Fala** é o que dizer.

Antes de começar: rode o ETL, abra o `.pbip`, clique em *Atualizar* e limpe todas as segmentações.

## Abertura (30 s)

**Ação:** abrir na página 1, Visão Geral do Suporte.

**Fala:** Na Etapa 3 usamos o Power BI sobre o Data Warehouse que carregamos na Entrega 2. São oito páginas, cada uma respondendo a uma pergunta de negócio ligada às KPIs da Entrega 1. A única mudança na arquitetura é que o Power BI lê as tabelas que o ETL exporta em CSV, o que permite abrir o relatório em qualquer máquina sem driver de banco.

## 1. Visão Geral do Suporte (1 min 30 s)

**Ação:** mostrar os seis cartões e o gráfico por ano. Depois escolher 2025 na segmentação Ano e voltar para "Tudo".

**Fala:** A pergunta é se o suporte cumpre os prazos e como a demanda evolui. São 6.173 chamados; 63,3% resolvidos dentro do SLA, 72,5% no primeiro contato e só 1,7% reabertos. No gráfico, a queda de 2020 é a pandemia, com 204 chamados. A linha laranja mostra o cumprimento do SLA subindo nos últimos anos. Filtrando 2025, ele chega a 76,8%.

## 2. Demanda e Sazonalidade (1 min 30 s)

**Ação:** apontar a série mensal, depois o gráfico por período acadêmico e os de hora e dia da semana.

**Fala:** Aqui a pergunta é quando a demanda acontece. Usando o calendário acadêmico que integramos à dimensão Tempo, vemos 3,24 chamados por dia útil em período letivo contra 2,11 no recesso. Os picos são às 9h e às 14h, com queda no almoço, e a sexta tem bem menos chamados. Isso ajuda a planejar a escala da equipe.

## 3. Prazos e SLA (2 min)

**Ação:** clicar na barra de Rede no gráfico "% dentro do SLA por área" e mostrar a matriz filtrando. Depois expandir a área Rede na matriz (botão +) para ver os problemas.

**Fala:** Esta página mostra onde os prazos não são cumpridos. Rede é a área com pior resultado, 45,3% dentro do SLA, enquanto Impressoras chega a 82,3%. Ao clicar em Rede, a matriz filtra, e expandindo vemos quais problemas puxam o resultado para baixo. A primeira resposta está na meta em 85,8% dos casos, então o atraso está na resolução, não no primeiro contato.

## 4. Equipe de Atendimento (1 min 30 s)

**Ação:** mostrar o gráfico por ano e nível e a dispersão. Clicar num ponto da dispersão e mostrar a tabela filtrando.

**Fala:** A pergunta é como a carga se distribui entre os técnicos. O N1 encerrou 4.063 chamados e o N2, 1.953. O N2 leva mais tempo, 153,8 horas úteis em média contra 66,4, porque recebe os casos mais complexos. Na dispersão, cada ponto é um técnico: quanto mais à direita, mais chamados; quanto mais alto, mais tempo.

## 5. Solicitantes e Locais (1 min)

**Ação:** mostrar os gráficos por centro e por prédio. Expandir um centro na matriz.

**Fala:** Aqui vemos quem e onde demanda. O CCENS abre mais chamados, 2.314, seguido do CCAE e da CASES. O Prédio Central concentra a maior parte, com 1.342. A matriz desce de centro para setor, e o setor com mais chamados é o Departamento de Farmácia e Nutrição.

## 6. Mapa do Campus (1 min 30 s)

**Ação:** abrir a página Mapa do Campus. Passar o mouse sobre a bolha do Departamental II para abrir a dica. Depois escolher "Rede" na segmentação Área, mostrar como as bolhas mudam e voltar para "Tudo".

**Fala:** Esta página faz a análise geográfica. Cada bolha é um prédio, na posição real do campus: o tamanho é o número de chamados e a cor é o % dentro do SLA, de laranja a verde. Quatro prédios, o Central, o Administrativo e os dois Departamentais, concentram 65% dos chamados. Passando o mouse no Departamental II, vemos 831 chamados e 55,9% no SLA, abaixo dos outros três, que ficam entre 66% e 69%. Filtrando só a área de Rede, o Departamental II cai para 31,5%: é o pior ponto de rede entre os prédios grandes. A posição dos prédios veio do mapa oficial do campus publicado pela UFES, e o desenho, do OpenStreetMap; é mais uma fonte integrada ao DW. Os seis prédios sem posição conhecida somam 63 chamados e aparecem no cartão ao lado.

## 7. Qualidade da Solução (1 min)

**Ação:** mostrar os cartões e os gráficos por área.

**Fala:** A última pergunta é se os problemas são resolvidos de primeira. A resolução no primeiro contato fica em 72,5%, e só 103 chamados reabriram. Laboratórios tem a maior taxa de reabertura entre as áreas, 3,2%.

## 8. Principais Resultados e fechamento (1 min 30 s)

**Ação:** abrir a página 8.

**Fala:** Resumindo: os prazos melhoraram muito, com o SLA subindo de 46,8% em 2021 para 76,8% em 2025 e o tempo médio de atendimento caindo de 125,8 horas em 2022 para 27,1. Rede continua sendo o gargalo. A demanda segue o calendário acadêmico, com picos de fevereiro a setembro. Como próximos passos, sugerimos priorizar o SLA de Rede, reforçar a equipe nos meses de pico e conferir o calendário acadêmico com as datas oficiais da UFES.

## Perguntas prováveis

| Pergunta | Resposta curta |
|---|---|
| Por que CSV e não conexão direta no banco? | Para abrir em qualquer máquina sem driver ODBC. Os CSVs são gerados pelo mesmo ETL que carrega o DW, a cada execução. |
| Como o % SLA é calculado? | Encerrados dentro da meta do problema ÷ encerrados, com o tempo e a meta em horas úteis (7h–18h, dias úteis, sem feriados). |
| Por que mostrar a mediana do TMA? | Poucos chamados muito longos puxam a média. A mediana (4,8 h úteis) mostra o caso típico. |
| Como mudar o nível de agregação? | Pelas hierarquias Ano › Mês, Área › Problema, Centro › Setor › Usuário e Nível › Técnico, expandindo as matrizes ou fazendo drill nos gráficos. |
| De onde vem a posição dos prédios no mapa? | Do mapa oficial do Campus Alegre que a UFES publica no Google My Maps, conferido com o contorno dos prédios no OpenStreetMap. Departamental I e II são aproximados pela posição dos departamentos que ficam neles. |
| Por que não usaram o mapa pronto do Power BI (Azure Maps)? | Ele precisa de internet e não mostra o desenho dos prédios do campus. Com a imagem do campus de fundo, o mapa funciona sem internet. Latitude e longitude estão no modelo, caso queiram trocar. |
| O calendário acadêmico é oficial? | As datas são aproximadas e ficam num arquivo editável. O ano de 2024, por exemplo, teve o calendário reprogramado pela greve. |
