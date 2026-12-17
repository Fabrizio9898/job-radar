"""Parámetros de búsqueda (config.json): una pestaña por sección y un solo botón Guardar."""
import ttkbootstrap as ttk

from ...datos import archivos
from ...widgets import desplazable
from .. import Pantalla
from . import agente, ajuste, filtros, mails, proyectos

PESTANAS = (filtros, ajuste, agente, proyectos, mails)


def combinar(destino, origen):
    """Une los valores de varias pestañas (agente y proyectos escriben las dos en 'agente')."""
    for clave, valor in origen.items():
        if isinstance(valor, dict) and isinstance(destino.get(clave), dict):
            destino[clave].update(valor)
        else:
            destino[clave] = valor


class PantallaParametros(Pantalla):
    titulo = "Parámetros de búsqueda"

    def construir(self):
        config = archivos.leer_config()
        arriba = ttk.Frame(self)
        arriba.pack(fill="x")
        ttk.Label(arriba, text="Parámetros de búsqueda", font="Titulo").pack(side="left")
        ttk.Button(arriba, text="Guardar", bootstyle="success", width=14, command=self.guardar).pack(side="right")
        ttk.Label(self, text="Solo la pestaña Filtros es obligatoria para buscar. Los campos con * no pueden quedar vacíos.",
                  bootstyle="light").pack(anchor="w", pady=(2, 10))
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        self.pestanas = []
        for modulo in PESTANAS:
            marco = ttk.Frame(notebook, padding=(0, 10, 0, 0))
            notebook.add(marco, text=f"  {modulo.Pestana.titulo}  ")
            pestana = modulo.Pestana(desplazable(marco), config)
            pestana.pack(fill="both", expand=True)
            self.pestanas.append(pestana)

    def guardar(self):
        errores = [e for p in self.pestanas for e in p.errores()]
        if errores:
            ttk.Messagebox.show_error("\n\n".join(errores[:12]), "Hay datos para corregir", parent=self)
            return
        cambios = {}
        for p in self.pestanas:
            combinar(cambios, p.valores())
        archivos.guardar_config(cambios)
        ttk.Messagebox.show_info("Los parámetros se guardaron en config.json.\nSe usan desde la próxima búsqueda.",
                                 "Guardado", parent=self)
