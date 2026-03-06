# rag/med_chat.py

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_config import get_connection
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# -----------------------------
# MODELS
# -----------------------------

embedding_model = OllamaEmbeddings(model="mxbai-embed-large")
model = ChatOllama(model="llama3.1:8b")


# -----------------------------
# RETRIEVE BASELINE CHUNKS
# -----------------------------


def retrieve_patient_chunks(patient_id, query_embedding, k=5):

    conn = get_connection()
    cursor = conn.cursor()

    vector_str = "[" + ",".join(map(str, query_embedding)) + "]"

    cursor.execute(
        """
        SELECT chunk_text
        FROM patient_embeddings
        WHERE patient_id = %s
        ORDER BY embedding <-> %s::vector
        LIMIT %s
        """,
        (patient_id, vector_str, k),
    )

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [r[0] for r in rows]


# -----------------------------
# RETRIEVE VISIT HISTORY
# -----------------------------


def retrieve_visit_history(patient_id, limit=5):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT visit_timestamp,
               test_type,
               input_values,
               model_risk_assessment,
               final_clinical_impression
        FROM visits
        WHERE case_id = %s
        ORDER BY visit_timestamp DESC
        LIMIT %s
        """,
        (patient_id, limit),
    )

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    visits_text = ""

    for v in rows:
        visits_text += f"""
Visit Date: {v[0]}
Test Type: {v[1]}
Input Values: {v[2]}
Risk Assessment: {v[3]}
Clinical Impression: {v[4]}
"""

    return visits_text


# -----------------------------
# MAIN QA FUNCTION
# -----------------------------


def ask_question(user_question, patient_id, chat_history):

    # ---- Step 1: Rewrite question ----

    if chat_history:
        messages = (
            [
                SystemMessage(
                    content="Rewrite the user's question so it becomes standalone and searchable. Only return the rewritten question."
                )
            ]
            + chat_history
            + [HumanMessage(content=f"New question: {user_question}")]
        )

        result = model.invoke(messages)
        search_question = result.content.strip()

    else:
        search_question = user_question

    # ---- Step 2: Generate embedding ----

    query_embedding = embedding_model.embed_query(search_question)

    # ---- Step 3: Retrieve baseline chunks

    chunks = retrieve_patient_chunks(patient_id, query_embedding, k=5)

    documents_text = "\n\n".join(chunks)

    # ---- Step 4: Retrieve visit history

    visit_history = retrieve_visit_history(patient_id)

    # ---- Step 5: Build prompt

    combined_input = f"""
You are a clinical decision support assistant.

Answer ONLY using the patient information provided below.

If the answer cannot be found in the record, say:
"I don't have enough information in the patient's record."

Patient ID: {patient_id}

Baseline Medical Record:
{documents_text}

Previous Visits:
{visit_history}

Question:
{user_question}
"""

    messages = (
        [
            SystemMessage(
                content="You are a clinical reasoning assistant. Answer strictly from patient records."
            )
        ]
        + chat_history
        + [HumanMessage(content=combined_input)]
    )

    result = model.invoke(messages)

    answer = result.content

    return answer, HumanMessage(content=user_question), AIMessage(content=answer)
