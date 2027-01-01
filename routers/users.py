from fastapi import APIRouter
from fastapi import Depends, HTTPException
from routers.auth import get_current_user
from database.store import follow_user, unfollow_user, user_exists
router = APIRouter()



@router.post('/users/{user_id}/follow')
def follow(user_id : int, current_user_id : int = Depends(get_current_user)):
        
    if user_id == current_user_id:
        raise HTTPException(status_code=400, detail="You cannot follow yourself")

    if not user_exists(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    follow_user(current_user_id, user_id)

    return {"message": "Successfully followed the user"}

@router.delete('/users/{user_id}/follow')
def unfollow(user_id : int, current_user_id : int = Depends(get_current_user)):



    if user_id == current_user_id:
        raise HTTPException(status_code=400, detail="You cannot unfollow yourself")

    if not user_exists(user_id):
        raise HTTPException(status_code=404, detail="User not found")

    unfollow_user(current_user_id, user_id)

    return {"message": "Successfully unfollowed the user"}