from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import APIKeyHeader
from models import createPost
from database.store import get_user_from_token, save_post, list_posts, read_post, remove_post, like_post, count_likes, unlike_post,edit_post
router = APIRouter()

auth_header = APIKeyHeader(name="Authorization", auto_error=False)


def get_current_user(authorization : str | None = Depends(auth_header)):

    user_id = get_user_from_token(authorization)
    if user_id is None:
        raise HTTPException(status_code=401,detail="Login First bro")
    return user_id



# for user to get likes, and to use in get_posts in the home feed,if no user is logged in, then return None
def get_optional_user(header: str | None = Depends(auth_header)):
    return get_user_from_token(header)
    

@router.post("/posts", status_code=201)
def create_post(post: createPost, owner_id : int = Depends(get_current_user)):
    
    post_id = save_post(owner_id, post.text)           
    return {"message": "Post created successfully", "post_id": post_id}


@router.get("/posts")
def get_posts(user_id : int | None = Depends(get_optional_user)):



    posts = list_posts(user_id)
    return {"posts" : posts}


@router.get("/posts/{post_id}")
def get_post(post_id: int):

    post = read_post(post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")


    return {"id":post_id,"owner_id":post.owner_id,"text":post.text}


@router.delete("/posts/{post_id}")
def delete_post(post_id : int, user_id : int = Depends(get_current_user)):

    post = read_post(post_id)

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")


    post_owner_id = post.owner_id
    
    if post_owner_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorised to do this ,sorry mate")

    remove_post(post_id)

    return {"message" : "Successfully deleted mate"}



@router.post("/posts/{post_id}/like")
def like(post_id : int, user_id : int = Depends(get_current_user)):
    
    post = read_post(post_id)
    if post is None:
        raise HTTPException(status_code=404,detail="Post not found bro")

    like_post(user_id,post_id)
    count = count_likes(post_id)
    return {"post_id": post_id, "likes": count}



@router.delete("/posts/{post_id}/like")
def unlike(post_id : int, user_id : int = Depends(get_current_user)):

    post = read_post(post_id)
    if post is None:
        raise HTTPException(status_code=404,detail="Post not found bro")

    unlike_post(user_id,post_id)
    count = count_likes(post_id)
    return {"post_id": post_id, "likes": count}



@router.patch("/posts/{post_id}")
def edit(newPost : createPost,post_id : int, user_id :int = Depends(get_current_user)):

    post = read_post(post_id) #reading the post
    if not post:
        raise HTTPException(status_code=404, detail='No such post exists mate')
    post_owner_id = post.owner_id #getting post owner id

    if post_owner_id != user_id: 
        raise HTTPException(status_code=403, detail="You cant edit others post mate")
    

    message = edit_post(post_id,newPost.text)

    return {"message": "Post updated successfully", "post_id": post_id}
