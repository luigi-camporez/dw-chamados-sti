# ETL — Chamados STI/UFES

Processo que lê o histórico do sistema de chamados, trata e integra os dados e carrega o esquema estrela do Data Warehouse.

## Executar

```bash
python -m pip install -r requirements.txt
python run_etl.py
```

Rode de dentro desta pasta (`etl/`). Cada execução apaga e recarrega todo o DW (*full reload*), então o resultado é sempre o mesmo.

| Entrada | Saída |
|---|---|
| `../dados/brutos/dump-helpdesk-202609181736.sql` | `../data_warehouse/dw_chamados.db` (DW em SQLite) |
| `../dados/complementares/calendario_academico.csv` | `../data_warehouse/export/*.csv` (fonte do Power BI) |
| `../dados/complementares/predios_ufes_alegre.csv` | posição dos prédios na `dim_local` |
| | `../data_warehouse/staging/raw/*.csv` (cópia fiel da origem) |
| | `logs/` e `../documentacao/antes_depois.md` |

## Outras opções

```bash
# Ler do MySQL transacional em vez do dump
set ETL_MYSQL_FONTE=mysql+pymysql://root:senha@localhost:3306/helpdesk
python run_etl.py --fonte mysql

# Gravar o DW num MySQL (crie antes o banco: CREATE DATABASE dw_chamados;)
python run_etl.py --dw-url "mysql+pymysql://root:senha@localhost:3306/dw_chamados?charset=utf8mb4"
```

## Módulos

| Arquivo | Etapa |
|---|---|
| `run_etl.py` | Orquestra as etapas em ordem |
| `config.py` | Caminhos, fonte, destino, expediente e regras configuráveis |
| `etl/dump_parser.py` | Lê o `.sql` do mysqldump sem servidor MySQL |
| `etl/extract.py` | Extração (dump ou MySQL) para o staging |
| `etl/fontes_externas.py` | Feriados nacionais, calendário acadêmico e posição dos prédios |
| `etl/mapa_campus.py` | Converte latitude/longitude dos prédios em posição na imagem do mapa |
| `etl/transform.py` | Limpeza, métricas derivadas, dimensões e fato |
| `etl/load.py` | DDL, carga do DW e exportação dos CSVs |
| `etl/validate.py` | 35 verificações SQL e resumo dos KPIs |
| `etl/evidencias.py` | Exemplos antes/depois |
| `etl/registro.py` | Log e registro das transformações |

## Imagem do mapa do campus

`gerar_mapa_campus.py` desenha a imagem de fundo da página "Mapa do Campus" a partir da geometria do OpenStreetMap (`../dados/complementares/osm_campus_alegre.txt`). A imagem já vem pronta em `../dashboards/Chamados_STI.Report/StaticResources/RegisteredResources/MapaCampusAlegre.png`; só é preciso gerar de novo se o enquadramento em `etl/mapa_campus.py` mudar:

```bash
python -m pip install matplotlib
python gerar_mapa_campus.py
```

Regras de negócio, transformações e dificuldades: [`../documentacao/etl_regras_e_transformacoes.md`](../documentacao/etl_regras_e_transformacoes.md).
