
from db import get_conn
from datetime import datetime, date

def mark_attendance(person_type, person_id):

    conn = get_conn()
    cur = conn.cursor()

    today = date.today()
    now = datetime.now()

    cur.execute("""
        SELECT id, entry_time, exit_time
        FROM attendance
        WHERE person_type=%s AND person_id=%s AND date=%s
    """, (person_type, person_id, today))

    rec = cur.fetchone()

    if rec is None:
        cur.execute("""
            INSERT INTO attendance (person_type, person_id, date, entry_time)
            VALUES (%s,%s,%s,%s)
        """, (person_type, person_id, today, now))
        msg = "Entry Marked"

    elif rec[2] is None:
        cur.execute("""
            UPDATE attendance SET exit_time=%s WHERE id=%s
        """, (now, rec[0]))
        msg = "Exit Marked"

    else:
        msg = None

    conn.commit()
    conn.close()

    return msg

