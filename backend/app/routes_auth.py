"""Authentification serveur : Argon2id + session HttpOnly côté serveur."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session as OrmSession

from .deps import get_current_user, get_db, require_user
from .models import AuditLog, User, UserSession
from .security import (
    SESSION_COOKIE,
    SESSION_TTL_SECONDS,
    hash_token,
    new_session_token,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginPayload(BaseModel):
    email: str
    password: str


def public_user(user: User) -> dict:
    return {"id": user.id, "email": user.email, "name": user.name, "role": user.role}


@router.post("/login")
def login(payload: LoginPayload, response: Response, db: OrmSession = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if user is None or not user.is_active or not verify_password(user.password_hash, payload.password):
        db.add(AuditLog(user_id=None, action="login", resource=email, result="denied"))
        db.commit()
        # Message identique quel que soit le motif : pas de fuite d'information.
        raise HTTPException(status_code=401, detail="Identifiants invalides")

    token = new_session_token()
    db.add(
        UserSession(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=datetime.now(timezone.utc) + timedelta(seconds=SESSION_TTL_SECONDS),
        )
    )
    db.add(AuditLog(user_id=user.id, action="login", resource=email, result="ok"))
    db.commit()

    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        secure=False,  # local HTTP ; passer à True derrière HTTPS
        max_age=SESSION_TTL_SECONDS,
        path="/",
    )
    return public_user(user)


@router.post("/logout")
def logout(request: Request, response: Response, db: OrmSession = Depends(get_db)):
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        session = db.query(UserSession).filter(UserSession.token_hash == hash_token(token)).first()
        if session is not None:
            session.revoked = True
            db.add(AuditLog(user_id=session.user_id, action="logout", resource="session", result="ok"))
            db.commit()
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"success": True}


@router.get("/me")
def me(user: User = Depends(require_user)):
    return public_user(user)
