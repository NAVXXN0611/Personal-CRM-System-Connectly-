import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import server


def table_count(conn, table):
    return dict(conn.execute(f"SELECT COUNT(*) AS count FROM {table}").fetchone())["count"]


def main():
    if not server.using_postgres():
        print("DATABASE_URL is not set to PostgreSQL. Add your Neon URL to .env or the environment.")
        return 1

    parsed = server.urlparse(server.DATABASE_URL)
    print("Neon/PostgreSQL configuration")
    print(f"Host: {parsed.hostname}")
    print(f"Database: {parsed.path.lstrip('/')}")
    print(f"SSL mode: {'sslmode=require' if 'sslmode=require' in parsed.query else 'not explicit'}")

    server.init_db()
    server.seed_db()

    with server.get_connection() as conn:
        current_db = dict(conn.execute("SELECT current_database() AS database").fetchone())["database"]
        current_user = dict(conn.execute("SELECT current_user AS user").fetchone())["user"]
        contacts = table_count(conn, "contacts")
        users = table_count(conn, "users")

    print(f"Connected database: {current_db}")
    print(f"Connected user: {current_user}")
    print(f"Contacts: {contacts}")
    print(f"Users: {users}")
    print("Neon database is ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
