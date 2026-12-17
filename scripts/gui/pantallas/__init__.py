"""Pantallas de la interfaz. Cada una recibe el contenedor, el navegador y sus datos."""
import ttkbootstrap as ttk

from .. import estilos


class Pantalla(ttk.Frame):
    titulo = ""

    def __init__(self, master, nav, **datos):
        super().__init__(master, padding=estilos.PAD)
        self.nav = nav
        self.construir(**datos)

    def construir(self, **datos):
        raise NotImplementedError
