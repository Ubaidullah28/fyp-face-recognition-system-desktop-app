
from db import get_conn

def verify_admin(username, password):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM admins WHERE username=%s AND password=%s",
        (username, password)
    )

    res = cur.fetchone()
    conn.close()

    return res is not None

