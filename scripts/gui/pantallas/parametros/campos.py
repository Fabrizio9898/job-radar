"""Ayudas para armar los formularios de parámetros."""
import string

import ttkbootstrap as ttk

from ...widgets import CampoTexto, etiqueta


def seccion(master, titulo, descripcion=""):
    marco = ttk.Labelframe(master, text=f" {titulo} ", padding=14)
    marco.pack(fill="x", pady=(0, 14), padx=(0, 12))
    if descripcion:
        ttk.Label(marco, text=descripcion, bootstyle="light", wraplength=820, justify="left").pack(anchor="w", pady=(0, 8))
    return marco


def numero(master, texto, valor, ayuda=None, desde=0, hasta=365, obligatorio=False):
    """Etiqueta + Spinbox; devuelve un IntVar-like (StringVar, se valida al guardar)."""
    caja = ttk.Frame(master)
    caja.pack(side="left", padx=(0, 28), anchor="n")
    etiqueta(caja, texto, ayuda, obligatorio).pack(anchor="w")
    var = ttk.StringVar(value="" if valor is None else str(valor))
    ttk.Spinbox(caja, from_=desde, to=hasta, textvariable=var, width=8).pack(anchor="w", pady=(4, 0))
    return var


def entero(var, nombre, errores, desde=0, hasta=365):
    try:
        n = int(var.get())
    except ValueError:
        errores.append(f"«{nombre}» tiene que ser un número.")
        return None
    if not desde <= n <= hasta:
        errores.append(f"«{nombre}» tiene que estar entre {desde} y {hasta}.")
    return n


def texto(master, titulo, valor, ayuda=None, alto=None):
    """Entry (alto=None) o CampoTexto multilínea. Devuelve objeto con get()."""
    etiqueta(master, titulo, ayuda).pack(anchor="w", pady=(6, 2))
    if alto:
        campo = CampoTexto(master, alto, valor)
        campo.pack(fill="x")
        return campo
    var = ttk.StringVar(value=valor or "")
    ttk.Entry(master, textvariable=var).pack(fill="x")
    return var


def variables_invalidas(plantilla, permitidas):
    """Variables {así} que no existen (se rompería el armado del texto)."""
    try:
        usadas = {campo for _, campo, _, _ in string.Formatter().parse(plantilla) if campo is not None}
    except ValueError:
        return {"llaves { } sin cerrar"}
    return usadas - set(permitidas)
