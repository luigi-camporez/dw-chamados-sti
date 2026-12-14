# Roteiro de apresentação — Entrega 2 (slides 7 a 13)

Parte de Luigi Camporez na apresentação da Entrega 2.

## Visão geral

Sua parte leva cerca de 9 minutos, com a demonstração ao vivo do ETL no slide 11. Os tempos abaixo partem de uma apresentação de uns 15 minutos para a dupla; ajuste se o professor der outro limite.

| Slide | Tema | Tempo |
| --- | --- | --- |
| 7 | Métricas derivadas das ocorrências | 1 min 30 s |
| 8 | Integração com fontes complementares | 1 min 15 s |
| 9 | Fuso horário UTC → Brasília | 1 min |
| 10 | Um chamado da origem à fato | 1 min 15 s |
| 11 | Carga validada + demo ao vivo | 2 min 30 s |
| 12 | Dificuldades e soluções | 1 min |
| 13 | Encerramento | 20 s |

**Antes de começar:**

- [ ] Rodar `python run_etl.py` em casa e conferir **33/33 OK — APROVADA** e os KPIs do slide 11.
- [ ] Deixar um terminal aberto na pasta do projeto, com fonte grande.
- [ ] Deixar o `dw_chamados.db` aberto num visualizador de SQLite (ex.: DB Browser for SQLite) e o `logs/validacao_*.md` mais recente.
- [ ] Ter prints do terminal e do relatório de validação como plano B.

**Passagem do colega para você (fim do slide 6):** "Essas foram as regras de limpeza. Agora eu mostro o que a gente calculou a partir das ocorrências, porque a origem não tem esses campos prontos."

## Slide 7 — Métricas derivadas das ocorrências (1 min 30 s)

**Mensagem principal:** a origem não tem campos de 1ª resposta, encerramento, reabertura nem nível; tudo isso foi reconstruído a partir da sequência de ocorrências de cada chamado.

**Fala:**

> "O sistema de chamados só guarda as ocorrências soltas, sem nenhum desses indicadores prontos. Então a gente derivou seis métricas a partir delas.
>
> A **1ª resposta** é a primeira ocorrência de um técnico, ignorando as edições automáticas do tipo 'o campo X foi alterado'.
>
> O **encerramento** é a última mensagem do sistema 'Chamado encerrado'. A gente usa só a mensagem exata, porque frases como 'o chamado pode ser encerrado' apareciam no meio do atendimento e davam falso encerramento. Chamado em aberto fica sem data, apontando para o membro −1.
>
> O **nível do atendente** vem do perfil no sistema: Administrador ou Operador é N2, os demais são N1.
>
> O **SLA** é medido em horas úteis: das 7h às 18h, de segunda a sexta, sem feriados. E a meta também foi convertida para a mesma unidade: '3 dias' viram 3 dias úteis de 11 horas.
>
> A **reabertura** exige atendimento entre dois encerramentos, ou um pedido explícito de reabertura. Assim, clique duplo em 'encerrar' não conta. São 104 chamados.
>
> E o **FCR** é o chamado encerrado por um único técnico, sem reabertura e sem troca de área."

**Se faltar tempo:** fale só de encerramento, SLA e reabertura; são as três regras que mais mudam os números.

## Slide 8 — Integração com fontes complementares (1 min 15 s)

**Mensagem principal:** feriados e calendário acadêmico entram na `dim_tempo` e já mostram sazonalidade: no período letivo há 3,24 chamados por dia útil, contra 2,11 no recesso.

**Fala:**

> "O enunciado pede integração com pelo menos uma outra fonte. A gente integrou duas, as duas dentro da dimensão tempo.
>
> A primeira são os **feriados nacionais**: 123 datas de 2017 a 2026, calculadas pela lei. Os fixos, mais os móveis, que dependem da Páscoa, como Carnaval e Corpus Christi. Eles definem o que é dia útil e entram direto no cálculo do SLA em horas úteis.
>
> A segunda é o **calendário acadêmico da UFES**: 22 períodos, entre letivo, recesso, ensino remoto e a suspensão na pandemia. Ele fica num arquivo seed editável.
>
> *\[aponte para a tabela à direita\]* Com isso já dá para ver a sazonalidade. No período letivo são 3,24 chamados por dia útil; no recesso, 2,11; no ensino remoto, 1,46; e na suspensão da pandemia, 0,44. Ou seja, o semestre letivo tem cerca de 50% mais demanda que o recesso."

**Atenção:** as datas do calendário ainda são aproximadas. Se perguntarem, diga que a próxima etapa é conferir com o calendário oficial; os números podem mudar um pouco.

## Slide 9 — Fuso horário UTC → Brasília (1 min)

**Mensagem principal:** o dump exporta as datas em UTC; sem converter, o pico de chamados aparece ao meio-dia e o expediente parece ir até as 22h.

**Fala:**

> "Esse foi o primeiro problema que a gente encontrou. *\[aponte para o gráfico laranja\]* Olhando o horário gravado no dump, o pico de chamados era ao meio-dia e tinha chamado aberto até as 22h, o que não faz sentido para um setor de TI que funciona em horário comercial.
>
> O motivo é que o mysqldump exporta colunas TIMESTAMP em UTC; o próprio cabeçalho do dump traz `TIME_ZONE='+00:00'`. Então a gente converte tudo para o fuso America/Sao\_Paulo, que já trata o horário de verão até 2019.
>
> *\[aponte para o gráfico verde\]* Depois da conversão, o padrão fica coerente: picos às 9h e às 14h, com queda no horário de almoço."

**Prova extra (se perguntarem):** a tabela `chamado` tem uma coluna `horario`, do tipo TIME, que o dump não converte. Ela fica a até 15 minutos do horário convertido em 68% dos chamados, contra só 9,6% do horário em UTC.

## Slide 10 — Um chamado da origem à fato (1 min 15 s)

**Mensagem principal:** o chamado 3 mostra o ETL inteiro num exemplo; ele também mostra por que a regra de SLA foi corrigida: estourou o prazo de solução, mas respondeu dentro do prazo.

**Fala:**

> "Para mostrar o antes e depois, a gente pegou o chamado 3.
>
> *\[aponte para a esquerda\]* Na origem ele é isso: uma descrição com HTML, 'Datashow com problemas', a data em UTC, e só códigos: status 3, problema 5, setor 9, prédio 3. E quatro ocorrências soltas, sem nenhum tempo calculado.
>
> *\[aponte para a direita\]* Na fato, ele virou uma linha legível. A abertura foi em 23 de março de 2017, às 9h53, já no horário de Brasília, num período letivo. Os códigos viraram a categoria, o centro, o setor e o prédio. A 1ª resposta veio em 225 minutos, de um técnico N1, dentro do prazo.
>
> E o atendimento levou 25,2 horas corridas, ou 12,2 horas úteis. A meta desse problema é '24 horas', que equivale a 1 dia útil, 11 horas de expediente. Então ele ficou **fora do SLA de solução**. Antes da correção, a gente comparava as horas úteis com as 24 horas de relógio, e esse chamado aparecia como dentro do prazo. Esse exemplo foi justamente o que mostrou o erro."

**Se perguntarem por que um datashow está como "Computador infectado":** a categoria é escolhida pelo próprio usuário ao abrir o chamado. Isso é uma limitação da base que a gente registrou.

## Slide 11 — Carga validada + demonstração ao vivo (2 min 30 s)

**Mensagem principal:** dos 6.218 chamados da origem saem 6.173 na fato, e as 33 verificações automáticas passam; o professor vê isso acontecer ao vivo.

**Fala no slide:**

> "*\[aponte para a conta\]* A origem tem 6.218 chamados. A gente removeu 45: 24 de teste e 21 duplicados. Ficaram 6.173 linhas na fato. E a validação não confere só a conta: ela confere chamado a chamado se o que sumiu é exatamente o que foi declarado como removido.
>
> No fim de cada carga rodam 33 verificações SQL: chaves únicas, nenhum órfão nas 8 chaves estrangeiras, flags coerentes com o status, tempos não negativos. Todas passam.
>
> *\[aponte para a tabela\]* E essa é a primeira leitura dos KPIs: 63,3% dos chamados resolvidos dentro do SLA de solução e 85,8% respondidos dentro do prazo. FCR de 72,5%, reabertura de 1,7%. A 1ª resposta tem mediana de 71 minutos.
>
> A gente mostra mediana porque a média é distorcida por poucos casos muito longos. A média de 1ª resposta dá 38 horas, por causa de chamados que ficaram parados semanas. No BI vamos mostrar as duas."

**Demonstração (troque para o terminal):**

1. "Agora vou mostrar que o processo é reexecutável. Ele apaga e recria o DW do zero."
2. Rode `python run_etl.py`. Leva poucos segundos.
3. Enquanto roda, narre as etapas que aparecem: extração das 9 tabelas, transformação, carga das 6 dimensões e da fato, validação.
4. Aponte para a linha **\[validação\] 33/33 OK** e para **APROVADA**.
5. Abra o relatório `logs/validacao_*.md` mais recente: "os mesmos KPIs do slide, gerados agora".
6. Se der tempo, abra o banco e mostre a `fato_atendimento` filtrada em `id_chamado = 3`: "o mesmo chamado do slide anterior".

**Se algo falhar:** não tente consertar na hora. Diga "vou mostrar a execução que rodei antes" e abra os prints do plano B.

## Slide 12 — Dificuldades e soluções (1 min)

**Mensagem principal:** os problemas que mais ensinaram foram os de regra: o fuso, o SLA com unidades misturadas e a detecção de teste e de reabertura.

**Fala:** não leia a tabela inteira; escolha três linhas.

> "Resumindo as principais dificuldades:
>
> O **fuso horário**, que já mostrei: tudo estava 3 horas adiantado.
>
> O **SLA**: medido em tempo corrido, metas curtas como 1 hora sempre estouravam. E quando passamos para horas úteis, a meta de 'N dias' continuava em tempo de relógio, misturando unidades. A solução foi converter a meta para dias úteis de 11 horas.
>
> E a **busca por texto**: procurar 'test' pegava textos reais como 'testado', e procurar 'encerrad' pegava frases que não eram encerramento. A solução nos dois casos foi usar regras exatas, e não busca solta por palavra.
>
> As outras linhas estão aí na tabela: edições automáticas que pareciam respostas, a nova regra de reabertura e o calendário acadêmico em arquivo seed."

## Slide 13 — Encerramento (20 s)

> "Com isso, o Data Warehouse está carregado, validado e pode ser recriado a qualquer momento com um comando. Na Etapa 3 a gente vai construir os dashboards no Power BI em cima desse DW, respondendo aos KPIs da Entrega 1. Obrigado, ficamos à disposição para perguntas."

## Perguntas prováveis e respostas curtas

**"Como vocês sabem que o dump está em UTC?"** O cabeçalho do dump define `TIME_ZONE='+00:00'` e as colunas são TIMESTAMP. Além disso, a coluna `horario` (TIME, que não é convertida) bate com o horário convertido em 68% dos chamados, contra 9,6% do horário em UTC.

**"Por que medir em horas úteis?"** O setor só atende em horário comercial. Um chamado aberto na sexta às 17h não deveria estourar uma meta de 1 hora durante o fim de semana.

**"Por que dois SLAs, de solução e de resposta?"** Algumas metas da origem só fazem sentido como tempo de resposta. Por exemplo, "Formatação de computador" tem meta de 25 minutos, o que é impossível como tempo de solução.

**"O SLA era 70,9% e agora é 63,3%. O que mudou?"** (se alguém viu a versão anterior) A meta "3 dias" estava em tempo de relógio e era comparada com minutos úteis. Na prática virava uns 6,5 dias úteis e inflava o resultado. Convertendo a meta para dias úteis, tempo e meta ficam na mesma unidade.

**"N1 e N2 são níveis reais de suporte?"** Não, são uma aproximação pelo perfil do usuário no sistema, que não registra nível de suporte. O FCR também é uma aproximação: "resolvido por um único técnico, sem reabertura".

**"Por que mediana e não média?"** Poucos chamados muito longos puxam a média. Em 2022, 50 chamados tiveram a 1ª resposta depois de mais de 30 dias. Por isso a média de 1ª resposta dá 38 horas, enquanto a mediana é de 71 minutos.

**"O calendário acadêmico é o oficial?"** As datas ainda são aproximadas e ficam num arquivo seed editável. Conferir com o calendário oficial da UFES é o próximo passo; basta editar o arquivo e rodar o ETL de novo.

**"E se rodar de novo, muda alguma coisa?"** Não. O ETL apaga e recria o DW do zero e chega aos mesmos números toda vez. É isso que a demonstração do slide 11 mostra.
