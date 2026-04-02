import matplotlib.pyplot as plt
import seaborn as sns

from .profiling import detect_primary_date_column, detect_primary_value_column


def plot_business_overview(df):
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
    date_col = detect_primary_date_column(df)
    value_col = detect_primary_value_column(df)

    if not numeric_cols and not categorical_cols and not date_col:
        print("No plottable columns were detected.")
        return

    sns.set_theme(style="whitegrid")

    fig_count = 0
    if numeric_cols:
        fig_count += min(2, len(numeric_cols))
    if categorical_cols:
        fig_count += 1
    if date_col and value_col:
        fig_count += 1

    fig, axes = plt.subplots(max(fig_count, 1), 1, figsize=(12, 5 * max(fig_count, 1)))
    if fig_count <= 1:
        axes = [axes]

    plot_idx = 0

    for col in numeric_cols[:2]:
        sns.histplot(df[col].dropna(), kde=True, ax=axes[plot_idx], color="#1f77b4")
        axes[plot_idx].set_title(f"Distribution of {col}")
        plot_idx += 1

    if categorical_cols:
        top_counts = df[categorical_cols[0]].astype(str).value_counts().head(10)
        sns.barplot(x=top_counts.values, y=top_counts.index, ax=axes[plot_idx], hue=top_counts.index, legend=False)
        axes[plot_idx].set_title(f"Top categories in {categorical_cols[0]}")
        axes[plot_idx].set_xlabel("Count")
        axes[plot_idx].set_ylabel(categorical_cols[0])
        plot_idx += 1

    if date_col and value_col:
        trend_df = df[[date_col, value_col]].dropna().copy().sort_values(date_col)
        trend_df["month"] = trend_df[date_col].dt.to_period("M").astype(str)
        monthly = trend_df.groupby("month", as_index=False)[value_col].sum()
        sns.lineplot(data=monthly, x="month", y=value_col, marker="o", ax=axes[plot_idx], color="#d62728")
        axes[plot_idx].set_title(f"Monthly trend of {value_col}")
        axes[plot_idx].tick_params(axis="x", rotation=45)

    plt.tight_layout()
    plt.show()
