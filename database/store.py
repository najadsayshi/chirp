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
        rows = conn.execute('''
            SELECT posts.id, posts.owner_id, posts.text, users.username,
                COUNT(likes.user_id) AS likes
            FROM posts
            JOIN users ON posts.owner_id = users.id
            LEFT JOIN likes ON likes.post_id = posts.id
            GROUP BY posts.id, users.username
            ORDER BY posts.id DESC
        ''').fetchall()



    for row in rows:
        results.append({"id": row[0], "owner_id": row[1], "text": row[2], "username": row[3], "likes": row[4]})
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



def like_post(user_id, post_id):  #Liking post , updated to like post in the database
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            "INSERT INTO likes (user_id, post_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
            (user_id, post_id)
        )


# You write these two:

# unlike_post(user_id, post_id)
# count_likes(post_id), using fetchone() and returning row[0]



def unlike_post(user_id,post_id):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute('DELETE FROM likes WHERE user_id = %s and post_id = %s',(user_id,post_id))


def count_likes(post_id):
    with psycopg.connect(DATABASE_URL) as conn:
        count = conn.execute('SELECT COUNT(*) from likes where post_id = %s',(post_id,)).fetchone()[0]
    return count
