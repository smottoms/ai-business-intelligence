import os

from dotenv import load_dotenv

from .config import DATA_PATH, DATE_COLUMNS, QUESTION
from .data_loader import load_business_data
from .profiling import summarize_dataframe
from .rag_pipeline import ask_insightforge, build_vector_store, create_business_documents
from .visualization import plot_business_overview


def main():
    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        raise EnvironmentError("OPENAI_API_KEY is missing. Add it to your environment or .env file.")

    df = load_business_data(DATA_PATH, date_columns=DATE_COLUMNS)
    summary = summarize_dataframe(df)

    print("InsightForge")
    print(f"Dataset shape: {df.shape}")
    print(f"Numeric columns: {summary['numeric_columns']}")
    print(f"Categorical columns: {summary['categorical_columns']}")
    print(f"Datetime columns: {summary['datetime_columns']}")

    plot_business_overview(df)

    documents = create_business_documents(df)
    vector_store = build_vector_store(documents)
    answer, _ = ask_insightforge(QUESTION, vector_store, df)

    print("\nGenerated Insight\n")
    print(answer)


if __name__ == "__main__":
    main()
