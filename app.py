from fastapi import FastAPI
from routers.posts import router as posts_router
from routers.users import router as users_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

@app.get("/")
async def root():
    return {"Message" : "Welcome to Najad's social media app xd"}
origins = [
    "http://localhost:5500",   # html server
    "http://localhost:3000", 
      "http://127.0.0.1:5500",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(posts_router)

app.include_router(users_router)