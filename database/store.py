class Post:
    def __init__(self, owner_id,text):
        self.owner_id = owner_id
        self.text = text



tokens = {"najad-token" : 7,"sara-token":10}

next_id = 101
posts = {42: Post(10,"Sara says Hi"),100 : Post(7,"Najad Says Hi")}

def get_user_from_token(header):

    if header is None:
        return None
    token = header.removeprefix("Bearer ")
    if token in tokens:
        return tokens[token]
    else:
        return None



def save_post(owner_id,text):
    global next_id  

    posts[next_id] = Post(owner_id, text)
    next_id += 1
    return next_id - 1

def list_posts():

    results = []

    for post_id,post in posts.items():
        results.append(
            {
                "id" : post_id,
                "owner_id" : post.owner_id,
                "text" : post.text
            }
        )
    return results



def read_post(post_id):
    if post_id not in posts:
        return None


    post = posts[post_id]
    return post



def remove_post(post_id):
    del posts[post_id]

