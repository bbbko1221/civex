"""Garantit que le paquet `src` local n'est pas eclipsé par un paquet externe."""
from pathlib import Path

import src

ROOT = Path(__file__).resolve().parents[1]


def test_local_src_package_wins():
    assert (ROOT / "src" / "__init__.py").exists()
    assert Path(src.__file__).resolve().is_relative_to(ROOT)
