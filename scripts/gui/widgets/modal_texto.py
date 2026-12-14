"""Ventana para leer un texto largo (la descripción de una oferta)."""
import webbrowser

import ttkbootstrap as ttk


def mostrar_texto(master, titulo, texto, subtitulo="", url=""):
    ventana = ttk.Toplevel(title=titulo, size=(760, 560), transient=master.winfo_toplevel())
    ventana.place_window_center()
    marco = ttk.Frame(ventana, padding=16)
    marco.pack(fill="both", expand=True)
    ttk.Label(marco, text=titulo, font="Subtitulo", wraplength=700, justify="left").pack(anchor="w")
    if subtitulo:
        ttk.Label(marco, text=subtitulo, bootstyle="light").pack(anchor="w", pady=(2, 8))
    botones = ttk.Frame(marco)
    botones.pack(side="bottom", fill="x", pady=(10, 0))  # antes que el texto, para que no lo tape
    caja = ttk.ScrolledText(marco, wrap="word", auto_hide=True, height=10)
    caja.pack(fill="both", expand=True)
    caja.insert("end", texto)
    caja.text.configure(state="disabled")
    ttk.Button(botones, text="Cerrar", bootstyle="secondary", command=ventana.destroy).pack(side="right")
    if url:
        ttk.Button(botones, text="Ir a la oferta ↗", bootstyle="primary",
                   command=lambda: webbrowser.open(url)).pack(side="right", padx=6)
    ventana.bind("<Escape>", lambda e: ventana.destroy())
    ventana.grab_set()
    return ventana
