# chirp

A small Twitter-like backend API built with **FastAPI** and **PostgreSQL**. Users can create, list, view and delete short text posts.

## Tech stack

- [FastAPI](https://fastapi.tiangolo.com/): web framework
- [Uvicorn](https://www.uvicorn.org/): ASGI server
- [PostgreSQL](https://www.postgresql.org/) via [psycopg 3](https://www.psycopg.org/psycopg3/): storage
- [python-dotenv](https://github.com/theskumar/python-dotenv): loads environment variables from `.env`

## Project structure

```
chirp/
├── app.py              # FastAPI app entry point
├── models.py           # Pydantic request models
├── routers/
│   └── posts.py        # /posts endpoints
├── database/
│   └── store.py        # Database access and token auth
├── test.py             # Quick script to print every row in the posts table
└── requirements.txt
```

## Getting started

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd chirp
python -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up the database

Create a PostgreSQL database and a `posts` table:

```sql
CREATE TABLE posts (
    id       SERIAL PRIMARY KEY,
    owner_id INTEGER NOT NULL,
    text     TEXT    NOT NULL
);
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/chirp
```

### 5. Run the server

```bash
uvicorn app:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive docs are at `http://127.0.0.1:8000/docs`.

## Authentication

Endpoints that change data need an `Authorization` header with a bearer token:

```
Authorization: Bearer <token>
```

For now, tokens are hardcoded in `database/store.py` for development:

| Token         | User ID |
|---------------|---------|
| `najad-token` | 1       |
| `sara-token`  | 2       |

## API endpoints

| Method   | Endpoint           | Auth | Description                       |
|----------|--------------------|------|-----------------------------------|
| `GET`    | `/`                | No   | Welcome message                   |
| `POST`   | `/posts`           | Yes  | Create a post                     |
| `GET`    | `/posts`           | No   | List all posts, newest first      |
| `GET`    | `/posts/{post_id}` | No   | Get a single post                 |
| `DELETE` | `/posts/{post_id}` | Yes  | Delete a post (owner only)        |

### Examples

**Create a post**

```bash
curl -X POST http://127.0.0.1:8000/posts \
  -H "Authorization: Bearer najad-token" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello chirp!"}'
```

```json
{ "message": "Post created successfully", "post_id": 1 }
```

**List posts**

```bash
curl http://127.0.0.1:8000/posts
```

```json
{ "posts": [ { "id": 1, "owner_id": 1, "text": "Hello chirp!" } ] }
```

**Get a post**

```bash
curl http://127.0.0.1:8000/posts/1
```

**Delete a post**

```bash
curl -X DELETE http://127.0.0.1:8000/posts/1 \
  -H "Authorization: Bearer najad-token"
```

### Error responses

| Status | Meaning                                   |
|--------|-------------------------------------------|
| `401`  | Missing or invalid token                  |
| `403`  | You're trying to delete someone else's post |
| `404`  | Post not found                            |

## Roadmap

- [ ] Real user accounts and login instead of hardcoded tokens
- [ ] Update (edit) posts
- [ ] Likes, replies and follows
- [ ] Automated tests
