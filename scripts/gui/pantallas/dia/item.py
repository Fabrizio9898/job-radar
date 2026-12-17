"""Tarjeta de una oferta: puesto, empresa, ajuste y botones comunes (Ver oferta, Ir a la oferta)."""
import webbrowser

from ... import estilos
from ...datos import resultados
from ...widgets import Tarjeta, mostrar_texto


def badges_de(fila):
    badges = []
    if fila.get("ajuste") in estilos.AJUSTE:
        badges.append(estilos.AJUSTE[fila["ajuste"]])
    if fila.get("estado") == "nueva":
        badges.append(("Sin postular", "secondary"))
    else:
        cuando = f" el {fila['postulada_el']}" if fila.get("postulada_el") else ""
        badges.append((f"{fila.get('estado', '').capitalize()}{cuando}", "info"))
    if fila.get("fuente"):
        badges.append((fila["fuente"], "light"))
    return badges


def ver_oferta(master, fila, texto):
    mostrar_texto(master, fila.get("puesto", ""), texto,
                  f"{fila.get('empresa', '')} · {fila.get('ubicacion', '')}", fila.get("url", ""))


def item_oferta(master, fila, subtitulo="", extra=(), link=True):
    """`extra`: botones propios de la pestaña. 'Ver oferta' solo aparece si hay descripción guardada."""
    botones = list(extra)
    texto = resultados.texto_oferta(fila)
    if texto:
        botones.append(("Ver oferta", "info-outline", lambda: ver_oferta(master, fila, texto)))
    if link and fila.get("url"):
        botones.append(("Ir a la oferta ↗", "primary", lambda: webbrowser.open(fila["url"])))
    titulo = f"{fila.get('puesto', '')} — {fila.get('empresa', '')}"
    lugar = fila.get("ubicacion", "")
    sub = " · ".join(filter(None, [subtitulo, lugar]))
    return Tarjeta(master, titulo, sub, badges_de(fila), botones).con_separador()
