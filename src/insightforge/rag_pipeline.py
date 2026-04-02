from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

from .config import CHAT_MODEL, EMBEDDING_MODEL
from .profiling import summarize_dataframe


def create_business_documents(df, max_rows: int = 250) -> list[Document]:
    docs = []
    summary = summarize_dataframe(df)

    schema_text = (
        f"Dataset schema overview. Rows: {summary['rows']}. Columns: {summary['columns']}. "
        f"Numeric columns: {summary['numeric_columns']}. "
        f"Categorical columns: {summary['categorical_columns']}. "
        f"Datetime columns: {summary['datetime_columns']}. "
        f"Duplicate rows: {summary['duplicate_rows']}."
    )
    docs.append(Document(page_content=schema_text, metadata={"type": "schema"}))

    if not summary["numeric_stats"].empty:
        numeric_stats = summary["numeric_stats"].round(2).reset_index().to_dict("records")
        docs.append(Document(page_content=f"Numeric profile: {numeric_stats}", metadata={"type": "numeric_profile"}))

    for col in summary["categorical_columns"][:8]:
        top_values = df[col].astype(str).fillna("Missing").value_counts().head(10).to_dict()
        docs.append(
            Document(
                page_content=f"Category distribution for {col}: {top_values}",
                metadata={"type": "category_distribution", "column": col},
            )
        )

    for idx, row in df.head(max_rows).iterrows():
        row_text = "; ".join(f"{col}={row[col]}" for col in df.columns)
        docs.append(Document(page_content=f"Business record {idx}: {row_text}", metadata={"type": "row", "row_index": int(idx)}))

    return docs


def build_vector_store(documents: list[Document]):
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)
    return FAISS.from_documents(documents, embeddings)


def ask_insightforge(question: str, vector_store, df, k: int = 6):
    retriever = vector_store.as_retriever(search_kwargs={"k": k})
    retrieved_docs = retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in retrieved_docs)

    summary = summarize_dataframe(df)
    business_context = (
        f"Rows={summary['rows']}, Columns={summary['columns']}, "
        f"Numeric columns={summary['numeric_columns']}, "
        f"Categorical columns={summary['categorical_columns']}, "
        f"Datetime columns={summary['datetime_columns']}"
    )

    prompt = f"""
You are InsightForge, an AI Business Intelligence Assistant.

Use the provided business-data context to answer the question.
Focus on trends, risks, anomalies, opportunities, and practical recommendations.
When evidence is limited, say so clearly.

Dataset summary:
{business_context}

Retrieved evidence:
{context}

Question:
{question}

Return your answer in the following structure:
1. Executive summary
2. Key trends
3. Risks or anomalies
4. Recommendations
5. Evidence used
"""

    llm = ChatOpenAI(model=CHAT_MODEL, temperature=0.2)
    response = llm.invoke(prompt)
    return response.content, retrieved_docs
