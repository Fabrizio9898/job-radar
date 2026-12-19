"""Carga config.json (o config.example.json si todavía no existe)."""
import json
import os
import pathlib
import re
import sys

# En el ejecutable de PyInstaller los datos del usuario están junto al .exe, no junto al código.
CONGELADO = getattr(sys, "frozen", False)
RAIZ = pathlib.Path(sys.executable).parent if CONGELADO else pathlib.Path(__file__).resolve().parent.parent


def comando_script(nombre):
    """Cómo correr otro script: con este Python, o con el mismo ejecutable y el nombre del script."""
    return [sys.executable, nombre] if CONGELADO else [sys.executable, "-u", str(RAIZ / "scripts" / f"{nombre}.py")]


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



def agregar_filtros(parser):
    """Filtros que se pueden pasar al correr y pisan los de config.json para esa corrida."""
    g = parser.add_argument_group("filtros (se combinan entre sí y con config.json)")
    g.add_argument("--palabras", action="append", metavar="P1,P2",
                   help="el título o la descripción tiene que decir alguna de estas palabras; repetido, tienen que estar todos los grupos")
    g.add_argument("--sin-palabras", metavar="P1,P2", help="descarta si el título o la descripción dice alguna de estas palabras")
    g.add_argument("--dias", type=int, metavar="N", help="solo avisos publicados en los últimos N días")
    g.add_argument("--anos-min", type=int, metavar="N", help="descarta avisos que piden menos de N años")
    g.add_argument("--anos-max", type=int, metavar="N", help="descarta avisos que piden más de N años")


def argumentos_de_filtro(args):
    """Rearma los filtros de la línea de comandos para pasárselos a otro script."""
    salida = []
    for grupo in args.palabras or []:
        salida += ["--palabras", grupo]
    for opcion, valor in (("--sin-palabras", args.sin_palabras), ("--dias", args.dias),
                          ("--anos-min", args.anos_min), ("--anos-max", args.anos_max)):
        if valor is not None:
            salida += [opcion, str(valor)]
    return salida


def _palabras(texto):
    """'backend, api' -> regex con cualquiera de las dos al principio de una palabra (api también encuentra apis)."""
    partes = [re.escape(p.strip()) for p in texto.split(",") if p.strip()]
    return rf"\b(?:{'|'.join(partes)})" if partes else ""


def filtros(args=None):
    """Filtros de config.json con lo que se haya pasado al correr encima."""
    f = dict(CONFIG["filtros"])
    f.setdefault("anos_minimos", 0)
    grupos = f.get("palabras_si") or []
    f["palabras_si"] = [grupos] if isinstance(grupos, str) else list(grupos)
    f["palabras_no"] = f.get("palabras_no") or ""
    if args is None:
        return f
    f["palabras_si"] += [_palabras(g) for g in args.palabras or [] if _palabras(g)]
    if args.sin_palabras:
        f["palabras_no"] = "|".join(filter(None, [f["palabras_no"], _palabras(args.sin_palabras)]))
    for clave, valor in (("antiguedad_maxima_dias", args.dias), ("anos_minimos", args.anos_min), ("anos_maximos", args.anos_max)):
        if valor is not None:
            f[clave] = valor
    return f


CONFIG = cargar()
