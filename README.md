# 📊 Projeto Final — Análise de Dados de E-Commerce Brasileiro

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Wrangling-150458.svg)](https://pandas.pydata.org/)
[![Seaborn](https://img.shields.io/badge/Seaborn-Data%20Viz-4c72b0.svg)](https://seaborn.pydata.org/)
[![Looker Studio](https://img.shields.io/badge/Looker%20Studio-Dashboard%20Interativo-4285F4.svg)](https://datastudio.google.com/reporting/b3a1a553-62e6-448b-a0eb-694b8564d063)

Projeto final desenvolvido para a formação de **Analista de Dados**, abrangendo todo o ciclo de vida de um projeto real de Business Intelligence e Data Analytics: **seleção de dados relacionais, tratamento e limpeza (ETL), análise exploratória (EDA), geração de insights estratégicos e visualização interativa**.

---

## 🎯 Problema de Negócio
Uma operação nacional de comércio eletrônico precisa compreender seus principais motores de receita, o impacto do custo logístico (frete) na precificação e os gargalos de prazo de entrega por região do Brasil, visando otimizar margens e melhorar a experiência do cliente.

---

Segue o Link Look Studio:
[https://datastudio.google.com/reporting/d7d8638c-1873-4bfe-96a3-467210d7cebd](https://datastudio.google.com/reporting/d7d8638c-1873-4bfe-96a3-467210d7cebd](https://datastudio.google.com/reporting/d7d8638c-1873-4bfe-96a3-467210d7cebd)

## 🗂️ Estrutura do Repositório

```text
projeto-final-analise-dados/
├── data/
│   ├── raw/                          # 5 tabelas relacionais originais (dados brutos)
│   │   ├── olist_customers_dataset.csv
│   │   ├── olist_orders_dataset.csv
│   │   ├── olist_order_items_dataset.csv
│   │   ├── olist_order_payments_dataset.csv
│   │   └── olist_products_dataset.csv
│   └── processed/                    # Tabelas tratadas e base consolidada para BI
│       ├── customers_clean.csv
│       ├── orders_clean.csv
│       ├── order_items_clean.csv
│       ├── payments_clean.csv
│       ├── products_clean.csv
│       └── dataset_consolidado_looker.csv
├── scripts/
│   ├── 01_etl_limpeza.py             # Pipeline de limpeza, padronização e engenharia de atributos
│   └── 02_analise_exploratoria.py    # Script de estatística descritiva e geração de gráficos
├── notebooks/
│   └── projeto_final_analise_dados.ipynb  # Notebook interativo completo
├── reports/
│   ├── figures/                      # Visualizações de alta resolução geradas na EDA
│   ├── estatisticas_descritivas.csv  # Tabela resumo (média, mediana, desvio padrão, min/max)
│   └── relatorio_analise_exploratoria.md  # Relatório executivo com insights e recomendações
├── dashboard/
│   └── guia_looker_studio.md         # Roteiro completo para publicação no Looker Studio
├── requirements.txt                  # Dependências Python do projeto
├── .gitignore                        # Arquivos ignorados no controle de versão
└── README.md                         # Documentação principal do projeto
