# Exemplos de dados antes e depois das transformações
_Gerado na execução 20261209_142536_

## Exemplo 1 — chamado 129

### ANTES — `chamado` na origem

| coluna     | valor                                                                                      |
|:-----------|:-------------------------------------------------------------------------------------------|
| id         | 129                                                                                        |
| descricao  | <p>Solicito formatação dos computadores até então em uso pela Direção do CCENS e pelo Comi |
| solucao    | Computadores formatados e entregue.                                                        |
| patrimonio |                                                                                            |
| ramal      | 8903                                                                                       |
| data       | 2017-05-24 12:25:56                                                                        |
| horario    | 09:22:00                                                                                   |
| status     | 3                                                                                          |
| usuario    | 81                                                                                         |
| problema   | 6                                                                                          |
| setor      | 6                                                                                          |
| predio     | 2                                                                                          |
| local      | secretaria                                                                                 |
| anexo      |                                                                                            |

### ANTES — `ocorrencia` na origem (datas em UTC)

|   id | data                |   operador | descricao                                                                                                                                                                                        |
|-----:|:--------------------|-----------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|  475 | 2017-05-24 13:55:38 |         11 | Em atendimento.                                                                                                                                                                                  |
|  476 | 2017-05-24 14:44:25 |          3 | Computador sendo formato. Tem 2 computadores para serem entregues.                                                                                                                               |
|  478 | 2017-05-24 17:10:43 |         11 | Chamado encerrado com sucesso.                                                                                                                                                                   |
|  628 | 2017-06-29 17:37:22 |          5 | Computador da Direção do CCENS (Neuza)                                                                                                                                                           |
|      |                     |            | Desktop tombo nº 207819; Teclado tombo nº 207820; Monitor tombo nº 207821                                                                                                                        |
|      |                     |            | Comitê de Ética (servidora Roberta)                                                                                                                                                              |
|      |                     |            | Desktop tombo nº 211786; teclado tombo nº 221764; monitor tombo nº 221864.                                                                                                                       |
|  634 | 2017-06-30 18:43:21 |          5 | Aguardando no STI para entregar no novo destino dos mesmos.                                                                                                                                      |
|  660 | 2017-07-06 12:45:15 |          5 | Professor Mário Altoé do Dep. de Química e Física coletou Desktop tombo nº 211786; teclado tombo nº 221764; monitor tombo nº 221864, em 05/07/2017.                                              |
|  813 | 2017-07-26 11:42:16 |          5 | Computador da Direção do CCENS (Neuza) Desktop tombo nº 207819; Teclado tombo nº 207820; Monitor tombo nº 207821 foi entregue ao prof. Mario Altoé no dia 26/07/2017 para a prof. Luciana Alves. |
|  814 | 2017-07-26 11:46:14 |          5 | Chamado encerrado com sucesso.                                                                                                                                                                   |

### DEPOIS — linha da `fato_atendimento` com as dimensões

| coluna                     | valor                     |
|:---------------------------|:--------------------------|
| id_chamado                 | 129                       |
| data_abertura              | 2017-05-24                |
| dt_abertura                | 2017-05-24 09:25:56       |
| dt_1a_resposta             | 2017-05-24 10:55:38       |
| dt_encerramento            | 2017-07-26 08:46:14       |
| area                       | Manutenção                |
| problema                   | Problemas no computador   |
| prioridade                 | Normal                    |
| sla_descricao              | 24 horas                  |
| predio                     | Administrativo            |
| centro                     | CCENS                     |
| setor                      | Secretaria Geral do CCENS |
| tecnico                    | Juan Casa Grande          |
| nivel                      | N2                        |
| status                     | Encerrado                 |
| situacao                   | Encerrado                 |
| qtd_interacoes             | 8                         |
| qtd_tecnicos               | 3                         |
| tempo_1a_resposta_min      | 89.7                      |
| tempo_1a_resposta_util_min | 89.7                      |
| tempo_atendimento_min      | 90680.3                   |
| tempo_atendimento_util_min | 29000.3                   |
| sla_meta_min               | 1440                      |
| sla_meta_util_min          | 660                       |
| flag_sla_ok                | 0                         |
| flag_sla_resposta_ok       | 1                         |
| flag_fcr                   | 0                         |
| flag_reaberto              | 1                         |
| periodo_academico          | Letivo                    |

## Exemplo 2 — chamado 4

### ANTES — `chamado` na origem

| coluna     | valor                                                                                      |
|:-----------|:-------------------------------------------------------------------------------------------|
| id         | 4                                                                                          |
| descricao  | <p>Fornecimento de mouse para Professora Fernanda.</p>                                     |
| solucao    | Entregue o mouse usb a professora Fernanda, visto que o mouse que estava em seu computador |
| patrimonio |                                                                                            |
| ramal      | 8603                                                                                       |
| data       | 2017-03-23 12:55:06                                                                        |
| horario    | 09:54:00                                                                                   |
| status     | 3                                                                                          |
| usuario    | 12                                                                                         |
| problema   | 5                                                                                          |
| setor      | 9                                                                                          |
| predio     | 1                                                                                          |
| local      | Sala da Professora Fernanda                                                                |
| anexo      |                                                                                            |

### ANTES — `ocorrencia` na origem (datas em UTC)

|   id | data                |   operador | descricao                      |
|-----:|:--------------------|-----------:|:-------------------------------|
|    2 | 2017-03-23 13:01:24 |          5 | Em atendimento.                |
|    3 | 2017-03-23 13:03:52 |          5 | Chamado encerrado com sucesso. |

### DEPOIS — linha da `fato_atendimento` com as dimensões

| coluna                     | valor                            |
|:---------------------------|:---------------------------------|
| id_chamado                 | 4                                |
| data_abertura              | 2017-03-23                       |
| dt_abertura                | 2017-03-23 09:55:06              |
| dt_1a_resposta             | 2017-03-23 10:01:24              |
| dt_encerramento            | 2017-03-23 10:03:52              |
| area                       | Manutenção                       |
| problema                   | Computador infectado por vírus   |
| prioridade                 | Normal                           |
| sla_descricao              | 24 horas                         |
| predio                     | Prédio Central                   |
| centro                     | CCAE                             |
| setor                      | Departamento de Engenharia Rural |
| tecnico                    | Juan Casa Grande                 |
| nivel                      | N2                               |
| status                     | Encerrado                        |
| situacao                   | Encerrado                        |
| qtd_interacoes             | 2                                |
| qtd_tecnicos               | 1                                |
| tempo_1a_resposta_min      | 6.3                              |
| tempo_1a_resposta_util_min | 6.3                              |
| tempo_atendimento_min      | 8.77                             |
| tempo_atendimento_util_min | 8.77                             |
| sla_meta_min               | 1440                             |
| sla_meta_util_min          | 660                              |
| flag_sla_ok                | 1                                |
| flag_sla_resposta_ok       | 1                                |
| flag_fcr                   | 1                                |
| flag_reaberto              | 0                                |
| periodo_academico          | Letivo                           |

## Exemplo 3 — chamados removidos (teste e cancelados por duplicidade)

|   id | descricao                                                                                                                                                                                                                            |   status |   usuario | data                |
|-----:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------:|----------:|:--------------------|
|    1 | <p>teste</p>                                                                                                                                                                                                                         |        3 |         2 | 2017-03-22 12:09:45 |
|   55 | <p>O meu sistema SIE não esta conectando neste computador ; mesmo eu seguindo o programa de instalação UFES.</p>                                                                                                                     |        4 |         9 | 2017-04-10 12:24:11 |
|  205 | <p>Bom dia,</p><p>Gostaria de registrar a troca de memória ("DDR2") do cpu do Laboratório de Controle Microbiano de Insetos.</p><p>Att.</p><p>Hugo<br></p><p>P.s: O serviço foi executado pelo João Paulo.</p><p><br></p><p><br></p> |        4 |        99 | 2017-07-19 11:44:37 |
|  227 | <p>Instalar um computador novo no balcão de empréstimos da biblioteca.</p>                                                                                                                                                           |        4 |        52 | 2017-08-02 14:00:18 |
|  360 | <p>Computador do laboratório de Patologia Animal do Hospital Veterinário sem internet há mais de 6 anos e necessita de formatação.</p>                                                                                               |        4 |       136 | 2017-10-30 18:14:58 |
|  392 | <p>SECRETARIA DO DEPARTAMENTO ESTÁ COM DUAS (2) IMPRESSORAS QUE NÃO ESTÃO INSTALADAS E A IMPRESSORA UTILIZADA ESTÁ COM TONER ACABANDO.</p>                                                                                           |        4 |       146 | 2017-11-22 13:16:14 |

## Exemplo 4 — códigos decodificados

| Tabela | Antes | Depois |
|---|---|---|
| problema.prioridade | N / A / U | Normal / Alta / Urgente |
| usuario.funcao | A / O / M | Administrador / Operador / Comum → nível N2 / N1 |
| status (9 valores) | Aguardando, Em atendimento, Agendado… | situação: Em aberto / Encerrado / Cancelado / Não solucionado |
| sla (id) | 17 | 4320 min — '3 dias' (desnormalizado na dim_categoria) |
| meta de SLA | 4320 min ('3 dias', tempo corrido) | 1980 min úteis = 3 dias úteis de 11 h (sla_meta_util_min) |
