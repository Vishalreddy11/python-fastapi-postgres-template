from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from .db import try_create_engine_and_sessionmaker
from .models import Base
from .schemas import UserCreate, UserUpdate, UserOut
from .storage import InMemoryStorage, PostgresStorage, Storage


# Global storage chosen at startup
storage: Storage = InMemoryStorage()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global storage

    engine, session_factory, err = try_create_engine_and_sessionmaker()
    if engine and session_factory:
        # Create/check tables
        Base.metadata.create_all(bind=engine)
        storage = PostgresStorage(session_factory)
        app.state.storage_mode = "postgres"
    else:
        storage = InMemoryStorage()
        app.state.storage_mode = "memory"
        app.state.db_error = err

    yield

    # graceful shutdown: nothing special needed


app = FastAPI(
    title="User Profile Service (FastAPI + Swagger)",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/users", response_model=list[UserOut])
def list_users():
    return storage.list_users()


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate):
    # If DB is down, this will still store in memory.
    return storage.create_user(payload.name, payload.email, payload.role)


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: str):
    u = storage.get_user(user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return u


@app.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: str, payload: UserUpdate):
    u = storage.update_user(user_id, payload.name, payload.email, payload.role)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return u
