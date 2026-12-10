"""Connexion SQLAlchemy (PostgreSQL par défaut, configurable par variable d'environnement)."""
from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DEFAULT_DATABASE_URL = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex"


class Base(DeclarativeBase):
    pass


def database_url() -> str:
    return os.getenv("CIVEX_DATABASE_URL", DEFAULT_DATABASE_URL)


_engine = None
_session_factory = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(database_url(), pool_pre_ping=True, future=True)
    return _engine


def get_session_factory():
    global _session_factory
    if _session_factory is None:
        _session_factory = sessionmaker(
            bind=get_engine(), autoflush=False, expire_on_commit=False, future=True
        )
    return _session_factory


def reset_engine() -> None:
    """Réinitialise le moteur (utile quand CIVEX_DATABASE_URL change, ex. tests)."""
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None


def create_all() -> None:
    # Importe les modèles pour enregistrer les tables sur Base.metadata.
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=get_engine())
