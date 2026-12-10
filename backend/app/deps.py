"""Dépendances FastAPI : session base, utilisateur courant, autorisation."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session as OrmSession

from .db import get_session_factory
from .models import User, UserSession
from .rbac import can
from .security import SESSION_COOKIE, hash_token


def get_db():
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()


def get_current_user(request: Request, db: OrmSession = Depends(get_db)) -> User | None:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    session = (
        db.query(UserSession)
        .filter(UserSession.token_hash == hash_token(token), UserSession.revoked.is_(False))
        .first()
    )
    if session is None:
        return None
    expires = session.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < datetime.now(timezone.utc):
        return None
    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        return None
    return user


def require_user(user: User | None = Depends(get_current_user)) -> User:
    if user is None:
        raise HTTPException(status_code=401, detail="Non authentifié")
    return user


def enforce(db: OrmSession, user: User | None, action: str, project_id: int, step_key: str) -> None:
    """Point d'application unique de `can()` : lève 403 sans détail sur la ressource."""
    if not can(db, user, action, project_id, step_key):
        raise HTTPException(status_code=403, detail="Accès refusé")
