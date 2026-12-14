"""Fuentes: tus fuentes actuales y el catálogo por rubro. Se guardan en fuentes.json."""
import ttkbootstrap as ttk

from ...datos import archivos, catalogo
from ...widgets import desplazable
from .. import Pantalla
from .rubros import Catalogo
from .mis_fuentes import MisFuentes


class PantallaFuentes(Pantalla):
    titulo = "Fuentes"

    def construir(self):
        fuentes = catalogo.leer_fuentes()
        arriba = ttk.Frame(self)
        arriba.pack(fill="x")
        ttk.Label(arriba, text="Dónde se busca", font="Titulo").pack(side="left")
        ttk.Button(arriba, text="Guardar", bootstyle="success", width=14, command=self.guardar).pack(side="right")
        total = sum(len(v) for v in fuentes.values())
        ttk.Label(self, text=f"Hoy buscás en {total} fuentes. Los cambios se aplican al tocar «Guardar».",
                  bootstyle="light").pack(anchor="w", pady=(2, 10))
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)
        marco = ttk.Frame(self.notebook, padding=(0, 10, 0, 0))
        self.notebook.add(marco, text="  Catálogo por rubro  ")
        self.catalogo = Catalogo(marco, fuentes, self.sumar_puestos)
        self.catalogo.pack(fill="both", expand=True)
        marco = ttk.Frame(self.notebook, padding=(0, 10, 0, 0))
        self.notebook.add(marco, text="  Mis fuentes (avanzado)  ")
        self.mis = MisFuentes(desplazable(marco), fuentes)
        self.mis.pack(fill="both", expand=True)
        self.inicial = fuentes

    def guardar(self):
        # Primero lo editado a mano; encima, lo que cambió en el catálogo respecto de cómo estaba.
        fuentes = self.mis.valores()
        for (tipo, valor), variables in self.catalogo.marcas.items():
            antes = catalogo.activo(self.inicial, tipo, valor)
            if variables[0].get() != antes:
                catalogo.activar(fuentes, tipo, valor, variables[0].get())
        catalogo.guardar_fuentes(fuentes)
        total = sum(len(v) for v in fuentes.values())
        ttk.Messagebox.show_info(f"fuentes.json quedó con {total} fuentes.", "Fuentes guardadas", parent=self)
        self.nav.recargar()

    def sumar_puestos(self, rubro, sugeridos):
        config = archivos.leer_config()
        filtros = config.get("filtros", {})
        nuevo = catalogo.agregar_puestos(filtros.get("puesto_si", ""), sugeridos)
        if nuevo == filtros.get("puesto_si", ""):
            ttk.Messagebox.show_info("Esos puestos ya estaban en tus filtros.", rubro, parent=self)
            return
        archivos.guardar_config({"filtros": {"puesto_si": nuevo}})
        ttk.Messagebox.show_info(f"Se sumaron los puestos de «{rubro}» a «Puestos que sí».\n"
                                 "Revisá también «Puestos que no» en Parámetros → Filtros.", "Filtros actualizados", parent=self)
