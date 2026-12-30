from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import APIKeyHeader
from models import createPost
from database.store import get_user_from_token, save_post, list_posts, read_post, remove_post, like_post, count_likes, unlike_post
router = APIRouter()

auth_header = APIKeyHeader(name="Authorization", auto_error=False)



@router.post("/posts", status_code=201)
def create_post(post: createPost, authorization: str | None = Depends(auth_header)):
    owner_id = get_user_from_token(authorization)       
    if owner_id is None:                                
        raise HTTPException(status_code=401, detail="Invalid token")

    post_id = save_post(owner_id, post.text)           
    return {"message": "Post created successfully", "post_id": post_id}


@router.get("/posts")
def get_posts():

    posts = list_posts()
    return {"posts" : posts}


@router.get("/posts/{post_id}")
def get_post(post_id: int):

    post = read_post(post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")


    return {"id":post_id,"owner_id":post.owner_id,"text":post.text}


@router.delete("/posts/{post_id}")
def delete_post(post_id : int, authorization: str | None = Depends(auth_header)):

    owner_id = get_user_from_token(authorization)

    if owner_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")


    post = read_post(post_id)

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")


    post_owner_id = post.owner_id
    
    if post_owner_id != owner_id:
        raise HTTPException(status_code=403, detail="Not authorised to do this ,sorry mate")

    remove_post(post_id)

    return {"message" : "Successfully deleted mate"}



@router.post("/posts/{post_id}/like")
def like(post_id : int, authorization : str | None = Depends(auth_header)):
    user_id = get_user_from_token(authorization)
    if user_id is None:
        raise HTTPException(status_code=401,detail="Login bro , you need to login to like a post")

    post = read_post(post_id)
    if post is None:
        raise HTTPException(status_code=404,detail="Post not found bro")

    like_post(user_id,post_id)
    count = count_likes(post_id)
    return {"post_id": post_id, "likes": count}



@router.delete("/posts/{post_id}/like")
def unlike(post_id : int, authorization : str | None = Depends(auth_header)):
    user_id = get_user_from_token(authorization)
    if user_id is None:
        raise HTTPException(status_code=401,detail="Login bro , you need to login to like a post")

    post = read_post(post_id)
    if post is None:
        raise HTTPException(status_code=404,detail="Post not found bro")

    unlike_post(user_id,post_id)
    count = count_likes(post_id)
    return {"post_id": post_id, "likes": count}

