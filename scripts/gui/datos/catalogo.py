"""Fuentes: lo que hay en fuentes.json y el catálogo por rubro de catalogo_fuentes.json."""
from . import archivos, regex, rutas

# tipo de fuente -> (nombre visible, qué se escribe, de dónde sale)
TIPOS = {
    "greenhouse": ("Greenhouse", "empresa", "boards.greenhouse.io/<empresa>"),
    "lever": ("Lever", "empresa", "jobs.lever.co/<empresa>"),
    "ashby": ("Ashby", "empresa", "jobs.ashbyhq.com/<empresa>"),
    "workable": ("Workable", "empresa", "apply.workable.com/<empresa>"),
    "getonbrd": ("Get on Board", "búsqueda", "palabras a buscar (bolsa tech de LATAM)"),
    "himalayas": ("Himalayas", "búsqueda", "palabras a buscar (empleos remotos, todos los rubros)"),
    "remotive": ("Remotive", "búsqueda", "palabras a buscar (empleos remotos, todos los rubros)"),
    "remoteok": ("Remote OK", "búsqueda", "etiqueta, por ejemplo marketing o dev"),
    "remote_rocketship": ("Remote Rocketship", "búsqueda", "ruta, ej. country/argentina/jobs/backend-developer/"),
}


def leer_fuentes(ruta=None):
    return archivos.leer_json(ruta or rutas.FUENTES, {})


def guardar_fuentes(fuentes, ruta=None):
    archivos.guardar_json(ruta or rutas.FUENTES, {t: v for t, v in fuentes.items() if v or t in TIPOS})


def leer_catalogo(ruta=None):
    return archivos.leer_json(ruta or rutas.CATALOGO, {})


def items_de_rubro(rubro):
    """[(tipo, valor), ...] de un rubro del catálogo, en el orden de TIPOS."""
    return [(tipo, valor) for tipo in TIPOS for valor in rubro.get(tipo, [])]


def activo(fuentes, tipo, valor):
    return valor in fuentes.get(tipo, [])


def activar(fuentes, tipo, valor, si=True):
    lista = fuentes.setdefault(tipo, [])
    if si and valor not in lista:
        lista.append(valor)
    elif not si and valor in lista:
        lista.remove(valor)


def agregar_puestos(puesto_si, sugeridos):
    """Suma los puestos sugeridos de un rubro a la regex de 'puestos que sí', sin repetir."""
    actuales = regex.partir(puesto_si)
    return regex.unir(actuales + [p for p in sugeridos if p not in actuales])
