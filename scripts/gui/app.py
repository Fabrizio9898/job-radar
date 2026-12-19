"""Ventana principal de job-radar."""
import ttkbootstrap as ttk

from . import estilos
from .navegacion import Navegador
from .pantallas.inicio import PantallaInicio
from .widgets.desplazable import activar_rueda


def main():
    ventana = ttk.Window(title="job-radar", themename=estilos.TEMA, size=(1100, 760), minsize=(860, 560))
    estilos.configurar(ventana)
    activar_rueda(ventana)
    ventana.place_window_center()
    navegador = Navegador(ventana)
    navegador.pack(fill="both", expand=True)
    navegador.ir(PantallaInicio)
    ventana.mainloop()
