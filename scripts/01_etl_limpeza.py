import os
import numpy as np
import pandas as pd

RAW_DIR = "data/raw"
PROC_DIR = "data/processed"
os.makedirs(PROC_DIR, exist_ok=True)

def parse_mixed_datetime(series):
    """Padroniza datas que podem estar em formato ISO (YYYY-MM-DD) ou BR (DD/MM/YYYY)."""
    s1 = pd.to_datetime(series, format="%Y-%m-%d %H:%M:%S", errors="coerce")
    s2 = pd.to_datetime(series, format="%d/%m/%Y %H:%M:%S", errors="coerce")
    return s1.fillna(s2)

def run_etl():
    print("Iniciando pipeline de ETL e Tratamento de Dados...")

    # Carregamento
    customers = pd.read_csv(f"{RAW_DIR}/olist_customers_dataset.csv")
    products = pd.read_csv(f"{RAW_DIR}/olist_products_dataset.csv")
    orders = pd.read_csv(f"{RAW_DIR}/olist_orders_dataset.csv")
    items = pd.read_csv(f"{RAW_DIR}/olist_order_items_dataset.csv")
    payments = pd.read_csv(f"{RAW_DIR}/olist_order_payments_dataset.csv")

    # 1. Tratamento de Clientes
    customers["customer_city"] = (
        customers["customer_city"]
        .astype(str)
        .str.strip()
        .str.title()
    )
    customers["customer_state"] = customers["customer_state"].str.strip().str.upper()
    customers["customer_segment"] = customers["customer_segment"].fillna("Não Informado")

    # 2. Tratamento de Produtos
    products["product_category_name"] = products["product_category_name"].fillna("sem_categoria")
    # Corrigir pesos negativos ou ausentes pela mediana da categoria
    products.loc[products["product_weight_g"] <= 0, "product_weight_g"] = np.nan
    products["product_weight_g"] = products["product_weight_g"].fillna(
        products.groupby("product_category_name")["product_weight_g"].transform("median")
    )
    products["product_weight_g"] = products["product_weight_g"].fillna(products["product_weight_g"].median())

    # Nova coluna derivada 1: Volume cúbico do produto (cm³)
    products["product_volume_cm3"] = (
        products["product_length_cm"] * products["product_height_cm"] * products["product_width_cm"]
    )

    # 3. Tratamento de Pedidos
    orders = orders.drop_duplicates(subset=["order_id"], keep="first").copy()
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in date_cols:
        orders[col] = parse_mixed_datetime(orders[col])

    # Nova coluna derivada 2: Tempo real de entrega (em dias)
    orders["delivery_time_days"] = (
        (orders["order_delivered_customer_date"] - orders["order_purchase_timestamp"]).dt.total_seconds() / 86400.0
    ).round(2)

    # Nova coluna derivada 3: Diferença entre entrega estimada e real (positivo = adiantado, negativo = atrasado)
    orders["delivery_diff_days"] = (
        (orders["order_estimated_delivery_date"] - orders["order_delivered_customer_date"]).dt.total_seconds() / 86400.0
    ).round(2)

    # Nova coluna derivada 4: Flag de atraso na entrega
    orders["is_late"] = np.where(
        orders["delivery_diff_days"].isna(),
        "Em Trânsito / Não Entregue",
        np.where(orders["delivery_diff_days"] < 0, "Atrasado", "No Prazo")
    )

    # 4. Tratamento de Itens do Pedido
    items["price"] = (
        items["price"]
        .astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
        .astype(float)
    )
    items["shipping_limit_date"] = parse_mixed_datetime(items["shipping_limit_date"])

    # Nova coluna derivada 5: Valor total do item (preço + frete) e percentual do frete
    items["total_item_value"] = (items["price"] + items["freight_value"]).round(2)
    items["freight_ratio_pct"] = ((items["freight_value"] / items["total_item_value"]) * 100).round(2)

    # 5. Cruzamento de Dados (Tabela Analítica Consolidada - OBT para BI / Looker Studio)
    df_merged = (
        items
        .merge(orders, on="order_id", how="inner")
        .merge(customers, on="customer_id", how="left")
        .merge(products, on="product_id", how="left")
        .merge(
            payments.groupby("order_id", as_index=False).agg({
                "payment_type": "first",
                "payment_installments": "max",
                "payment_value": "sum"
            }),
            on="order_id",
            how="left"
        )
    )

    # Colunas temporais auxiliares para análise de séries temporais
    df_merged["order_year_month"] = df_merged["order_purchase_timestamp"].dt.to_period("M").astype(str)
    df_merged["order_day_of_week"] = df_merged["order_purchase_timestamp"].dt.day_name()

    # Salvar bases tratadas
    customers.to_csv(f"{PROC_DIR}/customers_clean.csv", index=False)
    products.to_csv(f"{PROC_DIR}/products_clean.csv", index=False)
    orders.to_csv(f"{PROC_DIR}/orders_clean.csv", index=False)
    items.to_csv(f"{PROC_DIR}/order_items_clean.csv", index=False)
    payments.to_csv(f"{PROC_DIR}/payments_clean.csv", index=False)
    df_merged.to_csv(f"{PROC_DIR}/dataset_consolidado_looker.csv", index=False)

    print(f"ETL concluído! Dataset consolidado salvo com {df_merged.shape[0]} linhas e {df_merged.shape[1]} colunas.")

if __name__ == "__main__":
    run_etl()
