import os
import re
from db_config import get_connection

DOCS_PATH = os.path.join("rag", "docs")


# -----------------------------
# EXTRACT PATIENT DETAILS
# -----------------------------


def extract_basic_info(text):

    name = None
    age = None
    gender = None
    condition_focus = None

    for line in text.splitlines():

        lower = line.lower()

        if lower.startswith("patient name"):
            name = line.split(":", 1)[1].strip()

        if lower.startswith("age"):
            try:
                age = int(line.split(":", 1)[1].strip())
            except:
                pass

        if lower.startswith("gender"):
            gender = line.split(":", 1)[1].strip()

        if lower.startswith("condition focus"):
            condition_focus = line.split(":", 1)[1].strip()

    if not name or not age or not gender:
        match = re.search(r"([A-Za-z.\s]+), a (\d+)-year-old (\w+)", text)
        if match:
            name = name or match.group(1).strip()
            age = age or int(match.group(2))
            gender = gender or match.group(3).capitalize()

    return name, age, gender, condition_focus


# -----------------------------
# CREATE TABLES
# -----------------------------


def create_tables(cursor):

    cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS patients (
        case_id TEXT PRIMARY KEY,
        patient_name TEXT,
        age INTEGER,
        gender TEXT,
        condition_focus TEXT,
        baseline_narrative TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    )

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS visits (
        visit_id SERIAL PRIMARY KEY,
        case_id TEXT REFERENCES patients(case_id) ON DELETE CASCADE,
        visit_timestamp TIMESTAMP,
        test_type TEXT,
        input_values JSONB,
        model_risk_assessment TEXT,
        final_clinical_impression TEXT
    );
    """
    )

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS patient_embeddings (
        id SERIAL PRIMARY KEY,
        patient_id TEXT,
        chunk_text TEXT,
        embedding VECTOR(1024)
    );
    """
    )

    # -----------------------------
    # VECTOR SEARCH INDEX
    # -----------------------------

    cursor.execute(
        """
    CREATE INDEX IF NOT EXISTS patient_embedding_index
    ON patient_embeddings
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
    """
    )

    cursor.execute("ANALYZE patient_embeddings;")


# -----------------------------
# MAIN SCRIPT
# -----------------------------


def main():

    if not os.path.exists(DOCS_PATH):
        raise FileNotFoundError("rag/docs directory not found")

    conn = get_connection()
    cursor = conn.cursor()

    print("Connected to PostgreSQL")

    create_tables(cursor)
    conn.commit()

    print("Tables verified/created")

    inserted = 0

    for file in os.listdir(DOCS_PATH):

        if not file.endswith(".txt"):
            continue

        case_id = file.replace(".txt", "")
        path = os.path.join(DOCS_PATH, file)

        with open(path, "r", encoding="utf-8") as f:
            text = f.read()

        name, age, gender, condition_focus = extract_basic_info(text)

        cursor.execute(
            """
            INSERT INTO patients(
                case_id,
                patient_name,
                age,
                gender,
                condition_focus,
                baseline_narrative
            )
            VALUES (%s,%s,%s,%s,%s,%s)
            ON CONFLICT (case_id) DO NOTHING
            """,
            (case_id, name, age, gender, condition_focus, text),
        )

        inserted += 1

    conn.commit()

    cursor.close()
    conn.close()

    print(f"{inserted} patient records inserted successfully.")


if __name__ == "__main__":
    main()
