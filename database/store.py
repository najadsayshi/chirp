import os
import psycopg
from dotenv import load_dotenv
from psycopg_pool import ConnectionPool


load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]

#database pooling
pool = ConnectionPool(DATABASE_URL,
                      max_size=5,
                      min_size=1,
                      open=True,
                      check=ConnectionPool.check_connection)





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

    with pool.connection() as conn:
        row = conn.execute(
            'INSERT INTO posts (owner_id,text) VALUES (%s,%s) RETURNING id',(owner_id,text)
        ).fetchone()
        return row[0]



def list_posts(user_id): #list all posts from the database

    results = []
    with pool.connection() as conn:
        rows = conn.execute('''
            SELECT posts.id, posts.owner_id, posts.text, users.username,
                COUNT(likes.user_id) AS likes
            FROM posts
            JOIN users ON posts.owner_id = users.id
            LEFT JOIN likes ON likes.post_id = posts.id
            GROUP BY posts.id, users.username
            ORDER BY posts.id DESC
        ''').fetchall()


    liked_post_ids = get_liked_post_ids(user_id)
    followed_user_ids = get_followed_user_ids(user_id)

    for row in rows:
        if row[0]  in liked_post_ids:
            liked_by_me = True
        else:
            liked_by_me = False

        if row[1] in followed_user_ids:
            followed_by_me = True
        else:
            followed_by_me = False
        results.append({"id": row[0], "owner_id": row[1], "text": row[2], "username": row[3], "likes": row[4], "liked_by_me" : liked_by_me, "followed_by_me":followed_by_me})
    return results




def read_post(post_id):  #reading one single post , updated to read from the databse

    with pool.connection() as conn:
        row = conn.execute(
            'SELECT owner_id,text FROM posts where id = %s',(post_id,)).fetchone()
    if row is None:
        return None

    return Post(row[0],row[1])


def remove_post(post_id): #delete single post from the database


    with pool.connection() as conn:
        conn.execute(
            'DELETE FROM posts where id = %s',(post_id,)
        )



def like_post(user_id, post_id):  #Liking post , updated to like post in the database
    with pool.connection() as conn:
        conn.execute(
            "INSERT INTO likes (user_id, post_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
            (user_id, post_id)
        )

def unlike_post(user_id,post_id):
    with pool.connection() as conn:
        conn.execute('DELETE FROM likes WHERE user_id = %s and post_id = %s',(user_id,post_id))


def count_likes(post_id):
    with pool.connection() as conn:
        count = conn.execute('SELECT COUNT(*) from likes where post_id = %s',(post_id,)).fetchone()[0]
    return count




def get_liked_post_ids(user_id):

    #we need to take get the posts_id where likes.user_id == user_id
    # and then put it into a set and then return 
    if user_id is None:
        return set()
    with pool.connection() as conn:
        posts_liked_by_user_id = conn.execute('SELECT post_id from likes where user_id = %s',(user_id,)).fetchall()

    liked_post_ids = set()
    for row in posts_liked_by_user_id:
        liked_post_ids.add(row[0])

    return liked_post_ids




def edit_post(post_id,text): #editing the post in the database

    with pool.connection() as conn:
        conn.execute('UPDATE posts SET text = %s WHERE id = %s',(text,post_id))




def follow_user(follower_id, followed_id): #following a user


    with pool.connection() as conn:
        conn.execute('INSERT INTO follows (follower_id,followed_id) VALUES (%s,%s) ON CONFLICT DO NOTHING',(follower_id,followed_id))


def unfollow_user(follower_id,followed_id): #unfollowing a user

    with pool.connection() as conn:
        conn.execute('DELETE FROM follows where follower_id = %s and followed_id = %s',(follower_id,followed_id))

def user_exists(user_id):  #checking if a user exists or no
    with pool.connection() as conn:
        row = conn.execute('SELECT id FROM users WHERE id = %s', (user_id,)).fetchone()

    if row:
        return True
    else:
        return False
    



def get_followed_user_ids(user_id):
    if user_id is None:
        return set()
    with pool.connection() as conn:
        followed = conn.execute('SELECT followed_id FROM follows where follower_id  = %s',(user_id,)).fetchall()

    followed_user_ids = set()

    for row in followed:
        followed_user_ids.add(row[0])

    return followed_user_ids
