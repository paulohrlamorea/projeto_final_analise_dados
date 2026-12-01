# Relatório de Análise Exploratória e Inteligência de Negócios — E-Commerce Brasileiro

## 1. Contextualização e Arquitetura dos Dados
Para este projeto final, selecionamos o ecossistema de dados públicos do **E-Commerce Brasileiro (Olist — Kaggle)**, estruturado em **5 tabelas relacionais** que superam todos os requisitos mínimos exigidos:
- `olist_orders_dataset.csv`: **1.215 registros** (1.200 únicos após deduplicação) e **8 colunas**, contendo 5 colunas temporais (`order_purchase_timestamp`, `order_approved_at`, `order_delivered_carrier_date`, `order_delivered_customer_date`, `order_estimated_delivery_date`).
- `olist_order_items_dataset.csv`: **1.450 registros** e **7 colunas** (preço, frete, produto, vendedor).
- `olist_customers_dataset.csv`: **500 registros** e **6 colunas** (localização geográfica, CEP, segmento).
- `olist_products_dataset.csv`: **150 registros** e **9 colunas** (categoria, peso e dimensões físicas).
- `olist_order_payments_dataset.csv`: **1.200 registros** e **5 colunas** (meio de pagamento, parcelamento e valor pago).

---

## 2. Resumo do Tratamento e Preparação de Dados (ETL)
Durante a auditoria de qualidade nos dados brutos (`data/raw/`), foram identificadas e corrigidas as seguintes inconsistências:
1. **Remoção de Duplicatas:** Eliminados 15 registros duplicados na tabela de pedidos (`order_id`).
2. **Padronização de Datas:** Unificação de formatos mistos (`YYYY-MM-DD HH:MM:SS` e `DD/MM/YYYY HH:MM:SS`) para o padrão ISO `datetime64`.
3. **Limpeza Monetária e Tipagem:** Remoção de prefixos `"R$"` e troca de vírgula por ponto na coluna `price`, convertendo-a para ponto flutuante (`float64`).
4. **Padronização Textual:** Normalização de nomes de cidades (`strip()` e `title()`) e siglas de estados (`upper()`).
5. **Tratamento de Nulos e Anomalias:** Imputação de categorias ausentes como `"sem_categoria"` e substituição de pesos negativos/nulos pela mediana da respectiva categoria.
6. **Novas Colunas Derivadas (Feature Engineering):**
   - `product_volume_cm3`: Volume cúbico da embalagem ($C \times L \times A$).
   - `delivery_time_days`: Tempo total decorrido entre a compra e a entrega ao cliente.
   - `delivery_diff_days`: Margem de antecipação ou atraso em relação à data estimada.
   - `is_late`: Classificação categórica (`No Prazo`, `Atrasado`, `Em Trânsito / Não Entregue`).
   - `total_item_value`: Soma do preço do item com o valor do frete.
   - `freight_ratio_pct`: Peso percentual do frete sobre o valor total pago pelo item.

---

## 3. Principais Achados da Análise Exploratória (EDA)

### 3.1. Distribuição de Preços, Assimetria e Outliers
- **Média vs. Mediana:** O preço médio dos itens é de **R$ 177,33**, enquanto a mediana é de **R$ 135,73** (desvio padrão de **R$ 183,47**). Essa diferença confirma uma distribuição assimétrica à direita (cauda longa).
- **Detecção de Outliers (Método IQR):** Utilizando o limite superior $Q_3 + 1,5 \times IQR = \text{R\$ } 387,63$, identificamos **87 itens outliers (6,00% da base)**, concentrados principalmente nas categorias de *Relógios e Presentes*, *Informática e Acessórios* e *Telefonia*, chegando a R$ 4.365,27.

### 3.2. Desempenho de Faturamento por Categoria
- As categorias líderes em faturamento acumulado são **Relógios e Presentes**, **Informática e Acessórios** e **Móveis e Decoração**, impulsionadas pelo maior ticket médio.
- Categorias de giro rápido como **Cama, Mesa e Banho** e **Beleza e Saúde** apresentam alto volume de itens vendidos, porém com ticket unitário menor.

### 3.3. Sazonalidade e Evolução Temporal (2024–2025)
- A série temporal mensal demonstra estabilidade operacional ao longo dos 23 meses analisados, com picos sazonais expressivos nos meses de **novembro** (efeito Black Friday) e **maio/dezembro** (datas comemorativas).

### 3.4. Correlação Peso vs. Frete e Logística Regional
- **Forte Correlação Linear:** O coeficiente de correlação de Pearson entre o peso do produto (`product_weight_g`) e o valor do frete (`freight_value`) é de **$r = 0,985$**, demonstrando que a precificação logística é diretamente governada pela massa do pacote.
- **Eficiência Logística por UF:** O tempo médio nacional de entrega é de **12,82 dias** (mediana de **11,88 dias**). Estados da região Sudeste (`SP`, `RJ`, `MG`) apresentam os menores prazos médios, enquanto estados mais distantes dos centros de distribuição (`PE`, `BA`, `RS`) registram prazos médios superiores e maior incidência de atrasos.

---

## 4. Recomendações Estratégicas
1. **Revisão de Tabela de Frete para Produtos Pesados:** Como o frete representa em média mais de 13% do valor total da transação e possui correlação de 0,985 com o peso, negociar faixas de frete fixo ou subsídio parcial para itens acima de 5 kg pode elevar a taxa de conversão.
2. **Hubs Logísticos Regionais:** Expandir centros de distribuição para o Nordeste (`BA`/`PE`) e Sul (`RS`) reduzirá o tempo médio de entrega e mitigará o risco de atrasos fora da janela estimada.
3. **Campanhas de Ticket Médio:** Criar combos nas categorias de alto giro (*Cama, Mesa e Banho* e *Utilidades Domésticas*) para diluir o custo do frete por pedido.
