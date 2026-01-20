# Python FastAPI PostgreSQL Template

A minimal, Python API template built using FastAPI, designed for LLE environments with simple Container deployments.

This repository is intended to be cloned and extended by developers who want a clean starting point for building REST APIs with optional database persistence.

---

## Purpose of this template

This template provides:

- A clean FastAPI application structure
- Automatic Swagger / OpenAPI documentation
- PostgreSQL integration
- Safe fallback to in-memory storage if the database is unavailable

The goal is to keep things simple, predictable, and easy to adopt in enterprise environments.

---

## Project structure

```
.
├── app/
│   ├── main.py        # Application entry point
│   ├── db.py          # Database connection bootstrap
│   ├── models.py      # SQLAlchemy ORM models
│   ├── schemas.py     # Request/response schemas
│   └── storage.py     # Postgres + in-memory storage logic
│
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Why FastAPI

FastAPI is used because it provides:

- Automatic Swagger / OpenAPI generation
- Strong request and response validation
- High performance
- Simple and readable structure
- Long-term ecosystem support

Swagger UI is available automatically once the application is running.

---

## Purpose of the Dockerfile

The Dockerfile is the primary build artifact.

It:

1. Creates an isolated Python runtime
2. Installs application dependencies
3. Copies the application source code
4. Starts the API server

---

## Running the application without a database

```
pip install -r requirements.txt
uvicorn app.main:app --reload --port 80803
```

Open in browser:

- http://localhost:8080/docs

Behavior:

- The application attempts to connect to PostgreSQL
- If the database is unavailable, it automatically switches to in-memory mode
- All endpoints remain functional
- Data exists only for the lifetime of the process

---

## Running the application with PostgreSQL

Provide database configuration using environment variables:

```
db_host=<db-host> \
db_name=<db-name> \
db_user=<db-user> \
db_pass=<db-password> \
db_port=5432 \
```

Behavior:

- Database connection is established on startup
- Tables are created automatically if missing
- Data is persisted in PostgreSQL

---

## In-memory fallback behavior

If the database is unreachable or misconfigured:

- The application does not fail
- All requests operate on in-memory storage
- Data survives requests but not restarts

This behavior is intentional to allow the service to run without a hard database dependency.

---

## API endpoints

| Method | Endpoint | Description |
|------|--------|-------------|
| POST | /users | Create a user |
| GET | /users | List all users |
| GET | /users/{id} | Get user by ID |
| PUT | /users/{id} | Update a user |

All endpoints are available through Swagger UI.

---

## Developer notes

- This is a starter template, not a full framework
- Authentication and authorization are not included
- Database migrations are not included
- Structure is intentionally minimal and extensible