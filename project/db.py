
import psycopg2

DB_INIT_DONE = False

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    roll_no TEXT NOT NULL,
    email TEXT
);

CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    emp_id TEXT NOT NULL,
    email TEXT
);

CREATE TABLE IF NOT EXISTS face_embeddings (
    id SERIAL PRIMARY KEY,
    person_type TEXT NOT NULL,
    person_id INTEGER NOT NULL,
    embedding REAL[] NOT NULL
);

CREATE TABLE IF NOT EXISTS attendance (
    id SERIAL PRIMARY KEY,
    person_type TEXT NOT NULL,
    person_id INTEGER NOT NULL,
    date DATE NOT NULL,
    entry_time TIMESTAMP WITHOUT TIME ZONE,
    exit_time TIMESTAMP WITHOUT TIME ZONE
);
"""


def get_conn():
    global DB_INIT_DONE
    conn = psycopg2.connect(
        dbname="face_attendance",
        user="postgres",
        password="9092",
        host="localhost",
        port="5432"
    )

    if not DB_INIT_DONE:
        with conn.cursor() as cur:
            cur.execute(SCHEMA_SQL)
        conn.commit()
        DB_INIT_DONE = True

    return conn
