"""Mails que se mandaron ese día."""
from .item import item_oferta

TITULO = "Mails enviados"
CLAVE = "enviados"
VACIO = "Ese día no se envió ningún mail. Para enviarlos automáticamente, activá «Enviar mails» al buscar."


def llenar(lista, filas, pantalla):
    for f in filas:
        item_oferta(lista, f, f"Enviado a {f.get('contacto', '')}")
