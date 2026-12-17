"""Contenedor con barra de desplazamiento vertical, y la rueda del mouse para toda la app."""
import tkinter

import ttkbootstrap as ttk

# Elementos que usan la rueda ellos mismos: sobre ellos no se mueve la ventana.
CON_RUEDA_PROPIA = {"Listbox", "Treeview", "Text", "TSpinbox", "TCombobox"}


def desplazable(master, **pack):
    """Devuelve el frame interior (donde se ponen los widgets); el contenedor ya queda empaquetado."""
    # Barra fija: si se oculta y muestra con el mouse, cambia el ancho y se reacomodan todas las tarjetas.
    marco = ttk.ScrolledFrame(master, auto_hide=False, padding=0)
    marco.pack(**({"fill": "both", "expand": True} | pack))
    # La rueda de ttkbootstrap depende de <Enter>/<Leave> y falla con listas anidadas: la maneja activar_rueda().
    marco.disable_scrolling()
    return marco


def _desplazable_de(widget):
    """El ScrolledFrame que contiene al widget (o None)."""
    while widget is not None:
        if isinstance(widget, ttk.ScrolledFrame):
            return widget
        if isinstance(widget, tkinter.Canvas):  # el fondo del área con scroll, fuera de las tarjetas
            return next((c for c in widget.winfo_children() if isinstance(c, ttk.ScrolledFrame)), None)
        widget = widget.master
    return None


def _rueda(evento):
    widget = evento.widget
    if not isinstance(widget, tkinter.Misc) or widget.winfo_class() in CON_RUEDA_PROPIA:
        return
    marco = _desplazable_de(widget)
    if marco is not None:
        arriba = evento.num == 4 or getattr(evento, "delta", 0) > 0
        marco.yview_scroll(-1 if arriba else 1, "units")


def activar_rueda(raiz):
    """Una sola vez al iniciar: la rueda scrollea el área con scroll que está debajo del mouse."""
    for secuencia in ("<MouseWheel>", "<Button-4>", "<Button-5>"):  # Windows/macOS/Tk 9, y Linux con Tk 8.6
        raiz.bind_all(secuencia, _rueda, "+")
