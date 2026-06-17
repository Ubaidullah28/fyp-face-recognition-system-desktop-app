
from db import get_conn
from config import ADMIN_USERNAME, ADMIN_PASSWORD

def verify_admin(username, password):
    try:
        conn = get_conn()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM admins WHERE username=%s AND password=%s",
            (username, password)
        )

        res = cur.fetchone()
        conn.close()

        if res is not None:
            return True
    except Exception:
        # If DB/table isn't available (e.g. missing admins table), fall back
        # to the configured admin credentials instead of raising.
        pass

    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD

