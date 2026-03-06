from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db_config import get_connection

# -----------------------------
# LOAD PATIENT DOCUMENTS
# -----------------------------


def load_documents():

    print("Loading patient baseline narratives from PostgreSQL")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT case_id, baseline_narrative
        FROM patients
        """
    )

    rows = cursor.fetchall()

    documents = []

    for case_id, text in rows:

        doc = {"patient_id": case_id, "page_content": text}

        documents.append(doc)

    cursor.close()
    conn.close()

    print(f"Loaded {len(documents)} patient records")

    return documents


# -----------------------------
# CHUNKING LOGIC
# -----------------------------


def split_documents(documents, chunk_size=800, chunk_overlap=100):

    print("Splitting documents using RecursiveCharacterTextSplitter")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""],
    )

    all_chunks = []

    for doc in documents:

        patient_id = doc["patient_id"]

        chunks = text_splitter.split_text(doc["page_content"])

        for chunk in chunks:

            all_chunks.append({"patient_id": patient_id, "chunk_text": chunk})

    print(f"Total chunks created: {len(all_chunks)}")

    return all_chunks


# -----------------------------
# STORE EMBEDDINGS IN PGVECTOR
# -----------------------------


def create_vector_store(chunks):

    print("Creating embeddings and storing in PostgreSQL pgvector")

    conn = get_connection()
    cursor = conn.cursor()

    embedding_model = OllamaEmbeddings(model="mxbai-embed-large")

    for chunk in chunks:

        embedding = embedding_model.embed_query(chunk["chunk_text"])

        cursor.execute(
            """
            INSERT INTO patient_embeddings (patient_id, chunk_text, embedding)
            VALUES (%s, %s, %s)
            """,
            (chunk["patient_id"], chunk["chunk_text"], embedding),
        )

    conn.commit()

    cursor.close()
    conn.close()

    print("Embeddings stored successfully.")


# -----------------------------
# MAIN PIPELINE
# -----------------------------


def main():

    documents = load_documents()

    chunks = split_documents(documents)

    create_vector_store(chunks)


if __name__ == "__main__":
    main()
