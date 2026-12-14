# Data Warehouse

| Arquivo / pasta | Conteúdo |
|---|---|
| `dw_chamados.db` | DW em SQLite: 6 dimensões, a fato `fato_atendimento`, as tabelas de staging (`stg_*`) e o registro das transformações |
| `sql/ddl_dw.sql` | Criação do esquema estrela (executado pelo ETL a cada carga) |
| `sql/consultas_kpi.sql` | Consultas de demonstração dos KPIs |
| `export/` | As 7 tabelas da estrela em CSV (separador `;`, decimal `,`), lidas pelo Power BI |
| `staging/` | Cópia fiel das 9 tabelas de origem, gerada pelo ETL |

O DW é recriado por `etl/run_etl.py`. Para abrir o `.db`, use o DB Browser for SQLite.
