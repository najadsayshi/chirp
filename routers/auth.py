from fastapi import HTTPException,Depends
from fastapi.security import APIKeyHeader
from database.store import get_user_from_token

auth_header = APIKeyHeader(name="Authorization", auto_error=False)
def get_current_user(authorization : str | None = Depends(auth_header)):

    user_id = get_user_from_token(authorization)
    if user_id is None:
        raise HTTPException(status_code=401,detail="Login First bro")
    return user_id



# for user to get likes, and to use in get_posts in the home feed,if no user is logged in, then return None
def get_optional_user(header: str | None = Depends(auth_header)):
    return get_user_from_token(header)