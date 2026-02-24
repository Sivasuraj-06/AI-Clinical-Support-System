import os
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# ==============================
# LOAD VECTOR STORE
# ==============================

embedding_model = OllamaEmbeddings(model="mxbai-embed-large")
persistent_directory = "db/chroma_db"

db = Chroma(
    persist_directory=persistent_directory,
    embedding_function=embedding_model,
    collection_metadata={"hnsw:space": "cosine"}
)

model = ChatOllama(model="llama3.1:8b")

chat_history = []

# ==============================
# ASK QUESTION (PATIENT ISOLATED)
# ==============================

def ask_question(user_question, patient_id):
    print(f"\n--- You asked: {user_question} ---")

    # ---- Step 1: Rewrite question if chat history exists ----
    if chat_history:
        messages = [
            SystemMessage(
                content="Given the chat history, rewrite the new question to be standalone and searchable. Just return the rewritten question."
            ),
        ] + chat_history + [
            HumanMessage(content=f"New question: {user_question}")
        ]

        result = model.invoke(messages)
        search_question = result.content.strip()
        print(f"Searching for: {search_question}")
    else:
        search_question = user_question

    # ---- Step 2: Patient-Specific Retrieval ----
    retriever = db.as_retriever(
        search_kwargs={
            "k": 5,
            "filter": {"patient_id": patient_id}  # 🔥 KEY CHANGE
        }
    )

    docs = retriever.invoke(search_question)

    print(f"Found {len(docs)} relevant sections for patient {patient_id}")

    # ---- Step 3: Combine Retrieved Docs ----
    documents_text = "\n\n".join(doc.page_content for doc in docs)

    combined_input = f"""
You are a clinical assistant.

Answer ONLY using the patient record provided below.
If the answer is not found, say:
"I don't have enough information in the patient's record."

Patient ID: {patient_id}

Patient Record:
{documents_text}

Question:
{user_question}
"""

    messages = [
        SystemMessage(
            content="You are a clinical decision support assistant. Answer strictly from patient records."
        )
    ] + chat_history + [
        HumanMessage(content=combined_input)
    ]

    result = model.invoke(messages)
    answer = result.content

    # ---- Step 4: Update Chat History ----
    chat_history.append(HumanMessage(content=user_question))
    chat_history.append(AIMessage(content=answer))

    print(f"\nAnswer: {answer}")
    return answer


# ==============================
# CHAT LOOP
# ==============================

def start_chat():
    print("Clinical Decision Support Chat System")
    print("--------------------------------------")

    patient_id = input("Enter Patient ID (filename without .txt): ").strip()

    print(f"\nNow querying records for Patient: {patient_id}")
    print("Type 'quit' to exit.\n")

    while True:
        question = input("Doctor: ")

        if question.lower() == "quit":
            print("Session ended.")
            break

        ask_question(question, patient_id)


if __name__ == "__main__":
    start_chat()