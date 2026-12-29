import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]


class Post:
    def __init__(self, owner_id,text):
        self.owner_id = owner_id
        self.text = text



tokens = {"najad-token" : 1,"sara-token":2}

next_id = 101
posts = {42: Post(10,"Sara says Hi"),100 : Post(7,"Najad Says Hi")}

def get_user_from_token(header): #getting the user from the token provided in the header
 
    if header is None:
        return None
    token = header.removeprefix("Bearer ")
    if token in tokens:
        return tokens[token]
    else:
        return None



def save_post(owner_id,text): #saving the post to the database and returning the id of the post

    with psycopg.connect(DATABASE_URL) as conn:
        row = conn.execute(
            'INSERT INTO posts (owner_id,text) VALUES (%s,%s) RETURNING id',(owner_id,text)
        ).fetchone()
        return row[0]


def list_posts(): #list all posts from the database

    results = []
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute('SELECT id, owner_id, text FROM posts ORDER BY id DESC').fetchall()

    print(rows)
    for row in rows:
        results.append({"id": row[0], "owner_id": row[1], "text": row[2]})
    return results




def read_post(post_id):  #reading one single post , updated to read from the databse

    with psycopg.connect(DATABASE_URL) as conn:
        row = conn.execute(
            'SELECT owner_id,text FROM posts where id = %s',(post_id,)).fetchone()
    if row is None:
        return None

    return Post(row[0],row[1])


def remove_post(post_id): #delete single post from the database


    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            'DELETE FROM posts where id = %s',(post_id,)
        )

