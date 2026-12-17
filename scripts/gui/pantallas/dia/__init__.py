"""Revisar un día: pestañas con mails enviados, postuladas, con mail y sin mail."""
import ttkbootstrap as ttk

from ...datos import resultados
from ...widgets import desplazable
from .. import Pantalla
from . import pestana_con_mail, pestana_enviados, pestana_postuladas, pestana_sin_mail

PESTANAS = (pestana_sin_mail, pestana_con_mail, pestana_enviados, pestana_postuladas)
FILTROS = {"Todas": None, "Ajuste alto": "alto", "Ajuste medio": "medio", "Ajuste bajo": "bajo"}


class PantallaDia(Pantalla):
    titulo = "Revisar búsqueda"

    def construir(self, dia):
        self.dia = dia
        arriba = ttk.Frame(self)
        arriba.pack(fill="x")
        ttk.Label(arriba, text=resultados.fecha_legible(dia), font="Titulo").pack(side="left")
        self.filtro = ttk.StringVar(value="Todas")
        caja = ttk.Frame(arriba)
        caja.pack(side="right")
        ttk.Label(caja, text="Mostrar:").pack(side="left", padx=(0, 6))
        for texto in FILTROS:
            ttk.Radiobutton(caja, text=texto, value=texto, variable=self.filtro, bootstyle="primary-outline-toolbutton",
                            command=self.dibujar).pack(side="left", padx=1)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, pady=(12, 0))
        self.dibujar()

    def dibujar(self):
        actual = self.notebook.index("current") if self.notebook.tabs() else 0
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        resultados.olvidar_textos()
        datos = resultados.del_dia(resultados.leer_ofertas(), self.dia)
        ajuste = FILTROS[self.filtro.get()]
        for modulo in PESTANAS:
            filas = [f for f in datos[modulo.CLAVE] if ajuste is None or f.get("ajuste") == ajuste]
            marco = ttk.Frame(self.notebook, padding=(0, 8))
            self.notebook.add(marco, text=f"  {modulo.TITULO} ({len(filas)})  ")
            if not filas:
                ttk.Label(marco, text=modulo.VACIO, bootstyle="light", wraplength=600).pack(pady=40)
                continue
            modulo.llenar(desplazable(marco), filas, self)
        self.notebook.select(actual)
        self.update_idletasks()  # mismo motivo que en Navegador._mostrar: que se pinten los botones

    def marcar(self, url):
        if resultados.marcar_postulada(url):
            ttk.ToastNotification(title="Listo", message="La oferta quedó como postulada hoy.", duration=2500,
                                  bootstyle="success").show_toast()
        self.dibujar()
