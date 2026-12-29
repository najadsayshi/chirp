from fastapi import FastAPI
from routers.posts import router as posts_router


app = FastAPI()

@app.get("/")
async def root():
    return {"Message" : "Welcome to Najad's social media app xd"}


app.include_router(posts_router)