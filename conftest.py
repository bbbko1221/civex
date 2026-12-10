import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Les tests utilisent une base PostgreSQL dédiée, jamais la base de développement.
os.environ.setdefault(
    "CIVEX_DATABASE_URL", "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"
)
