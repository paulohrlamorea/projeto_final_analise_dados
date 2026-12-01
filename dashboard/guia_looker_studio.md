# Guia de Construção e Publicação do Dashboard Interativo — Looker Studio

Para cumprir a Etapa 4 do projeto e publicar o dashboard interativo no **Google Looker Studio**, utilize a base consolidada já limpa e cruzada disponível em:
`data/processed/dataset_consolidado_looker.csv`

---

## Passo 1: Conexão com a Fonte de Dados
1. Acesse [lookerstudio.google.com](https://lookerstudio.google.com/) e clique em **Criar > Relatório**.
2. Selecione o conector **Upload de arquivo** (ou suba `dataset_consolidado_looker.csv` para o **Google Sheets** e selecione o conector **Planilhas Google**).
3. Verifique a tipagem automática dos campos no Looker Studio:
   - `order_purchase_timestamp`: **Data e Hora (YYYYMMDDHH)**
   - `price`, `freight_value`, `total_item_value`, `payment_value`: **Moeda (BRL - Real Brasileiro)**
   - `customer_state`: **Geográfico > Subdivisão do país (1º nível)** (habilita o Mapa Coroplético do Brasil)
   - `delivery_time_days`, `product_weight_g`: **Número**

---

## Passo 2: Arquitetura das 6 Visualizações Recomendadas (Layout 16:9)

### Cabeçalho e Filtros Interativos (Controles)
- **Visão Geral (Cartões de Pontuação / Scorecards):**
  - *Faturamento Total:* `SUM(total_item_value)`
  - *Total de Pedidos:* `COUNT_DISTINCT(order_id)`
  - *Ticket Médio por Item:* `AVG(price)`
  - *Prazo Médio de Entrega (Dias):* `AVG(delivery_time_days)`
- **Filtros de Controle:** Controle de período (`order_purchase_timestamp`), Filtro suspenso de Estado (`customer_state`), Categoria (`product_category_name`) e Status de Entrega (`is_late`).

### Visualizações do Painel
1. **Gráfico de Série Temporal (Linha):**
   - *Dimensão:* `order_year_month`
   - *Métrica:* `SUM(total_item_value)` e `COUNT_DISTINCT(order_id)` (eixo secundário)
   - *Objetivo:* Monitorar tendência de crescimento e picos sazonais.
2. **Gráfico de Barras Horizontais (Ranking de Categorias):**
   - *Dimensão:* `product_category_name`
   - *Métrica:* `SUM(total_item_value)`
   - *Objetivo:* Identificar as categorias que lideram a receita.
3. **Mapa Geográfico (Geo Chart — Brasil):**
   - *Dimensão Geográfica:* `customer_state` (Região de zoom: Brasil)
   - *Métrica de Cor:* `SUM(total_item_value)` | *Métrica de Tamanho/Tooltip:* `AVG(delivery_time_days)`
   - *Objetivo:* Visualizar concentração de vendas por estado e gargalos regionais de entrega.
4. **Gráfico de Dispersão (Scatter Plot — Peso vs. Frete):**
   - *Dimensão:* `product_id`
   - *Eixo X:* `AVG(product_weight_g)` | *Eixo Y:* `AVG(freight_value)` | *Cor:* `product_category_name`
   - *Objetivo:* Demonstrar visualmente a correlação linear ($r = 0,98$) entre peso e custo logístico.
5. **Gráfico de Rosca (Donut Chart — Meios de Pagamento e SLA):**
   - *Gráfico A:* Dimensão `payment_type` | Métrica `COUNT_DISTINCT(order_id)`
   - *Gráfico B:* Dimensão `is_late` | Métrica `COUNT_DISTINCT(order_id)` (Taxa de entregas no prazo vs. atrasadas).
6. **Tabela Dinâmica (Pivot Table — Estado x Categoria):**
   - *Dimensão de Linha:* `customer_state`
   - *Dimensão de Coluna:* `customer_segment`
   - *Métricas:* `SUM(total_item_value)` e `AVG(delivery_time_days)` com formatação condicional (mapa de calor).

---

## Passo 3: Compartilhamento para Avaliação dos Mentores
1. Clique em **Compartilhar** no canto superior direito do Looker Studio.
2. Altere o acesso geral para **"Qualquer pessoa com o link pode visualizar"**.
3. Copie o link público do relatório e cole na seção correspondente do `README.md` antes de enviar o repositório ao GitHub.
