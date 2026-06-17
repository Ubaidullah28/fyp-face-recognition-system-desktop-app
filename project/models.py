# models.py

from db import get_conn


# ---------- STUDENTS ----------
def create_student(name, roll_no, email=None):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO students (name, roll_no, email) VALUES (%s,%s,%s) RETURNING id",
        (name, roll_no, email)
    )

    pid = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return pid


# ---------- EMPLOYEES ----------
def create_employee(name, emp_id, email=None):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO employees (name, emp_id, email) VALUES (%s,%s,%s) RETURNING id",
        (name, emp_id, email)
    )

    pid = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return pid


# ---------- EMBEDDINGS ----------
def save_embedding(person_type, person_id, emb):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO face_embeddings (person_type, person_id, embedding) VALUES (%s,%s,%s)",
        (person_type, person_id, emb.tolist())
    )

    conn.commit()
    conn.close()


def get_all_embeddings():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT person_type, person_id, embedding FROM face_embeddings")
    rows = cur.fetchall()

    conn.close()
    return rows


def delete_person_embeddings(person_type, person_id):
    """Delete all embeddings for a specific person."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM face_embeddings WHERE person_type=%s AND person_id=%s",
        (person_type, person_id)
    )

    conn.commit()
    conn.close()


def cleanup_orphaned_embeddings():
    """Delete embeddings for persons that no longer exist in the database."""
    conn = get_conn()
    cur = conn.cursor()

    # Delete embeddings for students that don't exist
    cur.execute("""
        DELETE FROM face_embeddings
        WHERE person_type='student' AND person_id NOT IN (
            SELECT id FROM students
        )
    """)

    # Delete embeddings for employees that don't exist
    cur.execute("""
        DELETE FROM face_embeddings
        WHERE person_type='employee' AND person_id NOT IN (
            SELECT id FROM employees
        )
    """)

    conn.commit()
    conn.close()


# ---------- PERSON FETCH ----------
def get_person(person_type, person_id):
    conn = get_conn()
    cur = conn.cursor()

    if person_type == "student":
        cur.execute("SELECT name, roll_no FROM students WHERE id=%s", (person_id,))
    else:
        cur.execute("SELECT name, emp_id FROM employees WHERE id=%s", (person_id,))

    res = cur.fetchone()
    conn.close()
    return res


def get_attendance_records(person_type):
    conn = get_conn()
    cur = conn.cursor()

    if person_type == "student":
        cur.execute("""
            SELECT s.name, s.roll_no, a.date, a.entry_time, a.exit_time
            FROM attendance a
            JOIN students s ON s.id = a.person_id
            WHERE a.person_type = %s
            ORDER BY a.date DESC, a.entry_time DESC
        """, (person_type,))
    else:
        cur.execute("""
            SELECT e.name, e.emp_id, a.date, a.entry_time, a.exit_time
            FROM attendance a
            JOIN employees e ON e.id = a.person_id
            WHERE a.person_type = %s
            ORDER BY a.date DESC, a.entry_time DESC
        """, (person_type,))

    rows = cur.fetchall()
    conn.close()
    return rows


def get_registered_students(search_text=None):
    conn = get_conn()
    cur = conn.cursor()

    if search_text:
        search_pattern = f"%{search_text.lower()}%"
        cur.execute(
            "SELECT name, roll_no, email FROM students WHERE LOWER(name) LIKE %s ORDER BY name",
            (search_pattern,)
        )
    else:
        cur.execute("SELECT name, roll_no, email FROM students ORDER BY name")

    rows = cur.fetchall()
    conn.close()
    return rows


def get_registered_employees(search_text=None):
    conn = get_conn()
    cur = conn.cursor()

    if search_text:
        search_pattern = f"%{search_text.lower()}%"
        cur.execute(
            "SELECT name, emp_id, email FROM employees WHERE LOWER(name) LIKE %s ORDER BY name",
            (search_pattern,)
        )
    else:
        cur.execute("SELECT name, emp_id, email FROM employees ORDER BY name")

    rows = cur.fetchall()
    conn.close()
    return rows


# ---------- ATTENDANCE ----------
def mark_attendance_db(person_type, person_id):

    from datetime import datetime, date, timedelta

    conn = get_conn()
    cur = conn.cursor()

    today = date.today()
    now = datetime.now()

    cur.execute("""
        SELECT id, entry_time, exit_time
        FROM attendance
        WHERE person_type=%s AND person_id=%s AND date=%s
        ORDER BY id DESC
        LIMIT 1
    """, (person_type, person_id, today))

    rec = cur.fetchone()

    if rec is None:
        cur.execute("""
            INSERT INTO attendance (person_type, person_id, date, entry_time)
            VALUES (%s,%s,%s,%s)
        """, (person_type, person_id, today, now))
        msg = "Entry"
        remaining_time = None

    elif rec[2] is None:
        entry_time = rec[1]
        if entry_time is None:
            msg = None
            remaining_time = None
        elif now - entry_time >= timedelta(minutes=3):
            cur.execute("""
                UPDATE attendance SET exit_time=%s WHERE id=%s
            """, (now, rec[0]))
            msg = "Exit"
            remaining_time = None
        else:
            msg = "Exit too soon"
            elapsed = now - entry_time
            remaining = timedelta(minutes=3) - elapsed
            remaining_time = remaining
    else:
        msg = None
        remaining_time = None

    if msg == "Exit":
        conn.commit()
    elif msg == "Entry":
        conn.commit()

    conn.close()
    return msg, remaining_time




def get_person_with_email(person_type, person_id):
    conn = get_conn()
    cur = conn.cursor()

    if person_type == "student":
        cur.execute("SELECT name, roll_no, email FROM students WHERE id=%s", (person_id,))
    else:
        cur.execute("SELECT name, emp_id, email FROM employees WHERE id=%s", (person_id,))

    res = cur.fetchone()
    conn.close()
    return res

