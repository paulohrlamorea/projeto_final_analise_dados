import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use("seaborn-v0_8-whitegrid")
FIG_DIR = "reports/figures"
os.makedirs(FIG_DIR, exist_ok=True)

def run_eda():
    df = pd.read_csv("data/processed/dataset_consolidado_looker.csv")
    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"])

    print("=== 1. ESTATÍSTICAS DESCRITIVAS (MÉDIA, MEDIANA, DISPERSÃO) ===")
    num_cols = ["price", "freight_value", "total_item_value", "product_weight_g", "delivery_time_days"]
    desc = df[num_cols].agg(["count", "mean", "median", "std", "min", "max"]).round(2)
    print(desc)
    desc.to_csv("reports/estatisticas_descritivas.csv")

    # Análise 1: Distribuição de Preços e Detecção de Outliers (IQR)
    Q1 = df["price"].quantile(0.25)
    Q3 = df["price"].quantile(0.75)
    IQR = Q3 - Q1
    upper_bound = Q3 + 1.5 * IQR
    outliers = df[df["price"] > upper_bound]
    print(f"\nOutliers de Preço (> R$ {upper_bound:.2f}): {len(outliers)} itens ({len(outliers)/len(df)*100:.2f}%)")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.histplot(df["price"], bins=40, kde=True, ax=axes[0], color="#1f77b4")
    axes[0].axvline(df["price"].mean(), color="red", linestyle="--", label=f"Média: R$ {df['price'].mean():.2f}")
    axes[0].axvline(df["price"].median(), color="green", linestyle="-.", label=f"Mediana: R$ {df['price'].median():.2f}")
    axes[0].set_title("Distribuição de Preços dos Produtos")
    axes[0].set_xlabel("Preço (R$)")
    axes[0].set_ylabel("Frequência")
    axes[0].legend()

    sns.boxplot(x=df["price"], ax=axes[1], color="#6baed6")
    axes[1].set_title("Boxplot de Preços (Identificação de Outliers)")
    axes[1].set_xlabel("Preço (R$)")
    plt.tight_layout()
    plt.savefig(f"{FIG_DIR}/01_distribuicao_outliers_preco.png", dpi=150)
    plt.close()

    # Análise 2: Receita Total e Ticket Médio por Categoria de Produto
    cat_summary = (
        df.groupby("product_category_name", as_index=False)
        .agg(
            total_receita=("total_item_value", "sum"),
            qtd_itens=("order_item_id", "count"),
            ticket_medio=("price", "mean")
        )
        .sort_values("total_receita", ascending=False)
    )
    plt.figure(figsize=(11, 6))
    sns.barplot(data=cat_summary, x="total_receita", y="product_category_name", palette="viridis")
    plt.title("Faturamento Total por Categoria de Produto (R$)")
    plt.xlabel("Faturamento Total (R$)")
    plt.ylabel("Categoria")
    for idx, row in enumerate(cat_summary.itertuples()):
        plt.text(row.total_receita + 500, idx, f"R$ {row.total_receita:,.0f}", va="center", fontsize=9)
    plt.tight_layout()
    plt.savefig(f"{FIG_DIR}/02_faturamento_por_categoria.png", dpi=150)
    plt.close()

    # Análise 3: Evolução Temporal de Vendas Mensais (Série Temporal)
    monthly = (
        df.groupby("order_year_month", as_index=False)
        .agg(receita_mensal=("total_item_value", "sum"), pedidos=("order_id", "nunique"))
        .sort_values("order_year_month")
    )
    plt.figure(figsize=(13, 5))
    sns.lineplot(data=monthly, x="order_year_month", y="receita_mensal", marker="o", linewidth=2.5, color="#2ca02c")
    plt.xticks(rotation=45)
    plt.title("Evolução Mensal do Faturamento (2024 - 2025)")
    plt.xlabel("Ano-Mês")
    plt.ylabel("Receita Mensal (R$)")
    plt.tight_layout()
    plt.savefig(f"{FIG_DIR}/03_evolucao_temporal_vendas.png", dpi=150)
    plt.close()

    # Análise 4: Correlação e Dispersão entre Peso do Produto e Valor do Frete
    corr_val = df[["product_weight_g", "freight_value"]].corr().iloc[0, 1]
    print(f"Correlação de Pearson (Peso x Frete): {corr_val:.4f}")
    plt.figure(figsize=(9, 6))
    sns.regplot(
        data=df, x="product_weight_g", y="freight_value",
        scatter_kws={"alpha": 0.45, "color": "#ff7f0e"},
        line_kws={"color": "#d62728", "label": f"Correlação r = {corr_val:.2f}"}
    )
    plt.title("Dispersão e Correlação: Peso do Produto (g) vs. Valor do Frete (R$)")
    plt.xlabel("Peso do Produto (gramas)")
    plt.ylabel("Valor do Frete (R$)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{FIG_DIR}/04_correlacao_peso_frete.png", dpi=150)
    plt.close()

    # Análise 5: Matriz de Correlação Multivariada + Desempenho Logístico por Estado
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    corr_matrix = df[["price", "freight_value", "product_weight_g", "product_volume_cm3", "delivery_time_days", "payment_installments"]].corr()
    sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", fmt=".2f", ax=axes[0], cbar=True)
    axes[0].set_title("Matriz de Correlação entre Variáveis Numéricas")

    state_perf = (
        df.dropna(subset=["delivery_time_days"])
        .groupby("customer_state", as_index=False)
        .agg(tempo_medio_entrega=("delivery_time_days", "mean"), total_pedidos=("order_id", "nunique"))
        .sort_values("tempo_medio_entrega", ascending=False)
    )
    sns.barplot(data=state_perf, x="customer_state", y="tempo_medio_entrega", ax=axes[1], palette="magma")
    axes[1].set_title("Tempo Médio de Entrega (Dias) por Estado (UF)")
    axes[1].set_xlabel("Estado (UF)")
    axes[1].set_ylabel("Dias Médios até a Entrega")
    plt.tight_layout()
    plt.savefig(f"{FIG_DIR}/05_correlacao_e_logistica_uf.png", dpi=150)
    plt.close()

    print("Análise Exploratória concluída e gráficos salvos em reports/figures/!")

if __name__ == "__main__":
    run_eda()
