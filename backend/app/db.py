import os
from psycopg2 import pool
from dotenv import load_dotenv

load_dotenv()

_pool = pool.SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    dsn=os.getenv("DATABASE_URL"),
)


def get_conn():
    return _pool.getconn()


def release_conn(conn):
    _pool.putconn(conn)


def fetch_all(query, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            cols = [d[0] for d in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]
    except Exception:
        conn.rollback()
        raise
    finally:
        release_conn(conn)


def execute(query, params=None):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            conn.commit()
            if cur.description:
                cols = [d[0] for d in cur.description]
                return [dict(zip(cols, row)) for row in cur.fetchall()]
            return None
    except Exception:
        conn.rollback()
        raise
    finally:
        release_conn(conn)
