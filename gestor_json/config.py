# config.py
from __future__ import annotations
import os

# (Opcional en dev) Cargar .env si está instalado python-dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()  # no falla si no hay .env
except Exception:
    pass

_TRUTHY = {"1","true","t","yes","y","on"}
_FALSY  = {"0","false","f","no","n","off"}
# Cambien default por True 
def _to_bool(v: str | None, default: bool=True) -> bool:
    if v is None:
        return default
    v = v.strip().lower()
    if v in _TRUTHY: return True
    if v in _FALSY:  return False
    return default

# 🔹 Bandera global: True → escribe en disco, False → dummy
USE_DISK: bool = _to_bool(os.getenv("USE_DISK"), default=True)
