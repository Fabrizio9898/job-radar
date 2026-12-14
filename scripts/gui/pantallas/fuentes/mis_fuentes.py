"""Mis fuentes: lo que hay hoy en fuentes.json, por plataforma, con agregar y quitar."""
import ttkbootstrap as ttk

from ...datos import catalogo
from ...widgets import ListaEditable


class MisFuentes(ttk.Frame):
    def __init__(self, master, fuentes):
        super().__init__(master)
        ttk.Label(self, text="Estas son las fuentes donde se busca en cada corrida. Para agregar una empresa, escribí el "
                             "nombre que aparece en el link de su página de empleos.",
                  bootstyle="light", wraplength=860, justify="left").pack(anchor="w", pady=(0, 10))
        self.listas = {}
        grilla = ttk.Frame(self)
        grilla.pack(fill="x")
        for i, (tipo, (nombre, que, ayuda)) in enumerate(catalogo.TIPOS.items()):
            lista = ListaEditable(grilla, f"{nombre} ({len(fuentes.get(tipo, []))})", fuentes.get(tipo, []),
                                  f"Escribí una {que}: {ayuda}", alto=6, literal=True)
            lista.grid(row=i // 2, column=i % 2, sticky="nsew", padx=(0, 16), pady=(0, 14))
            self.listas[tipo] = lista
        grilla.columnconfigure(0, weight=1, uniform="c")
        grilla.columnconfigure(1, weight=1, uniform="c")

    def valores(self):
        return {tipo: lista.get() for tipo, lista in self.listas.items()}
