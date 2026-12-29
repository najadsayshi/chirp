from pydantic import BaseModel

class createPost(BaseModel):
    text : str

class viewPost(BaseModel):
    token : str
