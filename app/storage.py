import uuid
from typing import Dict, List, Optional, Protocol

from sqlalchemy.orm import Session
from sqlalchemy import select

from .models import User


class Storage(Protocol):
    def create_user(self, name: str, email: str, role: str) -> User: ...
    def list_users(self) -> List[User]: ...
    def get_user(self, user_id: str) -> Optional[User]: ...
    def update_user(self, user_id: str, name: Optional[str], email: Optional[str], role: Optional[str]) -> Optional[User]: ...


class InMemoryStorage:
    """
    Fallback if DB connection fails. Keeps state only while server is running.
    Requirement: at minimum, POSTs are saved in memory. (We also support GET/PUT from memory.)
    """
    def __init__(self) -> None:
        self._users: Dict[str, User] = {}

    def create_user(self, name: str, email: str, role: str) -> User:
        u = User(id=str(uuid.uuid4()), name=name, email=email, role=role)
        self._users[u.id] = u
        return u

    def list_users(self) -> List[User]:
        return list(self._users.values())

    def get_user(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)

    def update_user(self, user_id: str, name: Optional[str], email: Optional[str], role: Optional[str]) -> Optional[User]:
        u = self._users.get(user_id)
        if not u:
            return None
        if name is not None:
            u.name = name
        if email is not None:
            u.email = email
        if role is not None:
            u.role = role
        return u


class PostgresStorage:
    def __init__(self, session_factory) -> None:
        self._SessionLocal = session_factory

    def create_user(self, name: str, email: str, role: str) -> User:
        with self._SessionLocal() as db:  # type: Session
            u = User(name=name, email=email, role=role)
            db.add(u)
            db.commit()
            db.refresh(u)
            return u

    def list_users(self) -> List[User]:
        with self._SessionLocal() as db:
            rows = db.execute(select(User)).scalars().all()
            return list(rows)

    def get_user(self, user_id: str) -> Optional[User]:
        with self._SessionLocal() as db:
            return db.get(User, user_id)

    def update_user(self, user_id: str, name: Optional[str], email: Optional[str], role: Optional[str]) -> Optional[User]:
        with self._SessionLocal() as db:
            u = db.get(User, user_id)
            if not u:
                return None
            if name is not None:
                u.name = name
            if email is not None:
                u.email = email
            if role is not None:
                u.role = role
            db.commit()
            db.refresh(u)
            return u
