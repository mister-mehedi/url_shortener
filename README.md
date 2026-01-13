# url_shortener

- Built and deployed a high-performance URL shortener using FastAPI, Redis, and Docker. 
- Architected a distributed system with caching strategies to reduce DB load, live on Render cloud.

## Core Stack
Technology,Version -> Purpose

Python,3.10 (Slim) -> Backend programming language.

FastAPI,0.100+ -> High-performance web framework.

PostgreSQL,15 -> Relational database (Permanent Storage).

Redis,7,In-memory key-value store (Caching).

Docker,29.1.4,Containerization.

Docker Compose,v2.40,Orchestration (Connecting App + DB + Redis).


### Key Libraries

    sqlalchemy: ORM for database interaction.

    psycopg2-binary: PostgreSQL adapter for Python.

    redis-py: Python client for Redis.

    uvicorn: ASGI server for running FastAPI.

    pydantic: Data validation and settings management.

### Frontend

    HTML5 / CSS3: Clean, responsive UI.

    JavaScript (ES6): Using fetch API for asynchronous backend communication.

### Initial Installation
docker --version

docker compose version

git --version

python3 --version

- verify: docker run hello-world

docker compose build

docker compose up

- view: Uvicorn running on http://0.0.0.0:8000

docker compose down