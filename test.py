import os
import psycopg

from dotenv import load_dotenv

load_dotenv()

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    rows = conn.execute("SELECT * FROM posts").fetchall()
    for row in rows:
        print(row)