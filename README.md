# chirp

A small Twitter-like backend API built with **FastAPI** and **PostgreSQL**. Users can create, list, view, edit, delete and like short text posts. A simple HTML frontend is included.

## Tech stack

- [FastAPI](https://fastapi.tiangolo.com/): web framework
- [Uvicorn](https://www.uvicorn.org/): ASGI server
- [PostgreSQL](https://www.postgresql.org/) via [psycopg 3](https://www.psycopg.org/psycopg3/): storage
- [psycopg_pool](https://www.psycopg.org/psycopg3/docs/advanced/pool.html): database connection pool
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
├── frontend/
│   └── index.html      # Single-page frontend (plain HTML/CSS/JS)
├── test.py             # Quick script to print every row in the posts table
├── test_speed.py       # Quick script to time database connections and queries
└── requirements.txt
```

## Getting started

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/najadsayshi/chirp.git
cd chirp
python -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up the database

Create a PostgreSQL database with `users`, `posts` and `likes` tables, and add the two development users:

```sql
CREATE TABLE users (
    id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username TEXT   NOT NULL UNIQUE
);

CREATE TABLE posts (
    id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner_id INTEGER NOT NULL REFERENCES users (id),
    text     TEXT    NOT NULL
);

CREATE TABLE likes (
    user_id INTEGER NOT NULL REFERENCES users (id),
    post_id INTEGER NOT NULL REFERENCES posts (id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, post_id)
);

-- On a fresh table these get ids 1 and 2, matching the hardcoded tokens (see Authentication)
INSERT INTO users (username) VALUES ('najad'), ('sara');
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

### 6. Open the frontend (optional)

With the API running, serve the `frontend` folder from a second terminal:

```bash
python -m http.server 5500 --directory frontend
```

Then open `http://localhost:5500`. Use port 5500, or 3000 on `localhost`: the API's CORS settings in `app.py` only allow those origins.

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

| Method   | Endpoint                | Auth | Description                                                 |
|----------|-------------------------|------|-------------------------------------------------------------|
| `GET`    | `/`                     | No   | Welcome message                                             |
| `POST`   | `/posts`                | Yes  | Create a post                                               |
| `GET`    | `/posts`                | No   | List all posts with usernames and like counts, newest first |
| `GET`    | `/posts/{post_id}`      | No   | Get a single post                                           |
| `PATCH`  | `/posts/{post_id}`      | Yes  | Edit a post's text (owner only)                             |
| `DELETE` | `/posts/{post_id}`      | Yes  | Delete a post (owner only)                                  |
| `POST`   | `/posts/{post_id}/like` | Yes  | Like a post                                                 |
| `DELETE` | `/posts/{post_id}/like` | Yes  | Remove your like from a post                                |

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
{ "posts": [ { "id": 1, "owner_id": 1, "text": "Hello chirp!", "username": "najad", "likes": 0, "liked_by_me": false } ] }
```

`liked_by_me` is always `false` unless you send a valid `Authorization` header.

**Get a post**

```bash
curl http://127.0.0.1:8000/posts/1
```

**Edit a post**

```bash
curl -X PATCH http://127.0.0.1:8000/posts/1 \
  -H "Authorization: Bearer najad-token" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello again!"}'
```

```json
{ "message": "Post updated successfully", "post_id": 1 }
```

Post text must be 1 to 200 characters, for both new posts and edits. Spaces at the start and end are removed first.

**Delete a post**

```bash
curl -X DELETE http://127.0.0.1:8000/posts/1 \
  -H "Authorization: Bearer najad-token"
```

**Like a post**

```bash
curl -X POST http://127.0.0.1:8000/posts/1/like \
  -H "Authorization: Bearer najad-token"
```

```json
{ "post_id": 1, "likes": 1 }
```

Liking the same post twice counts once. To unlike, send the same request with `-X DELETE`.

### Error responses

| Status | Meaning                                   |
|--------|-------------------------------------------|
| `401`  | Missing or invalid token                  |
| `403`  | You're trying to edit or delete someone else's post |
| `404`  | Post not found                            |
| `422`  | Invalid request body or id                |

## Performance

**Problem:** liking a post felt very slow.

**How I found it:** I timed the database connection and queries separately with `test_speed.py`. Connecting took about 0.6-0.7s, and each round trip to the database took about 0.096s. Every store function opened a new connection, and one like calls three of them. The database was also in a different region, far from the server.

**Results** for `POST /posts/{id}/like`, timed with curl:

| Setup                                           | Time                                  |
|-------------------------------------------------|---------------------------------------|
| New connection per query                        | ~3s (estimated from the measured parts) |
| With a connection pool (`psycopg_pool`)         | 1.15s                                 |
| Pool + database moved to London                 | 0.15s                                 |

**Why it still took 1.15s with a pool:** one like makes about 12 round trips, and 12 x 0.096s = 1.15s. The time was network distance, not SQL.

## Roadmap

- [ ] Real user accounts and login instead of hardcoded tokens
- [x] Update (edit) posts
- [x] Likes
- [ ] Replies and follows
- [ ] Automated tests
