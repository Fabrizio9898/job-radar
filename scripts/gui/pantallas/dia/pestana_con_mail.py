"""Ofertas con un mail de contacto: hay un borrador listo para revisar y enviar."""
import os
import subprocess
import sys

from .item import item_oferta
from ...datos import resultados

TITULO = "Con mail"
CLAVE = "con_mail"
VACIO = "Ninguna oferta de ese día trae un mail de contacto."


def abrir_archivo(ruta):
    if sys.platform.startswith("win"):
        os.startfile(ruta)  # noqa: S606
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(ruta)])


def llenar(lista, filas, pantalla):
    for f in filas:
        extra = []
        eml = resultados.borrador(f)
        if eml:
            extra.append(("Abrir borrador", "success", lambda r=eml: abrir_archivo(r)))
        if f.get("estado") == "nueva":
            extra.append(("Ya me postulé", "success-outline", lambda u=f["url"]: pantalla.marcar(u)))
        item_oferta(lista, f, f"Contacto: {f.get('contacto', '')}", extra)
