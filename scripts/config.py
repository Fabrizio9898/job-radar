"""Carga config.json (o config.example.json si todavía no existe)."""
import json
import os
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def cargar():
    ruta = RAIZ / "config.json"
    if not ruta.exists():
        ruta = RAIZ / "config.example.json"
    return json.loads(ruta.read_text(encoding="utf-8"))


def cargar_env():
    """Lee .env (EMAIL_USER, EMAIL_APP_PASSWORD) sin pisar variables ya definidas."""
    ruta = RAIZ / ".env"
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


CONFIG = cargar()
