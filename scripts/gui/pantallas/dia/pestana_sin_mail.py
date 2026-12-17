"""Ofertas sin mail: se aplica desde el link de la oferta."""
from .item import item_oferta

TITULO = "Sin mail (se aplica en el link)"
CLAVE = "sin_mail"
VACIO = "La búsqueda de ese día no encontró ofertas sin mail."


def llenar(lista, filas, pantalla):
    for f in filas:
        item_oferta(lista, f, "", [("Ya me postulé", "success-outline", lambda u=f["url"]: pantalla.marcar(u))] if f.get("estado") == "nueva" else [])
