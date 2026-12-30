
import os
import time
import psycopg
from dotenv import load_dotenv

load_dotenv()

start = time.time()
conn = psycopg.connect(os.environ["DATABASE_URL"])
print("connect:", time.time() - start)

for i in range(3):
    start = time.time()
    conn.execute("SELECT 1").fetchone()
    print("query:", time.time() - start)

conn.close()