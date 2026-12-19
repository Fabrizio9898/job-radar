"""Empresas a las que se postuló por el link ese día."""
from .item import item_oferta

TITULO = "Postuladas por link"
CLAVE = "postuladas"
VACIO = "Ese día no marcaste postulaciones por link. Usá «Ya me postulé» en la pestaña «Sin mail»."


def llenar(lista, filas, pantalla):
    for f in filas:
        item_oferta(lista, f, f"Estado: {f.get('estado', '')}")
