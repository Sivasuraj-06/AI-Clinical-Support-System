import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "database": "clinical_docs",
    "user": "postgres",
    "password": "your_password",
    "port": 5432,
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)
