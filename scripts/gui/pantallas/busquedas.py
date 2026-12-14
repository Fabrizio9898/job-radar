"""Búsquedas: un item por día con sus números y el botón Revisar."""
import ttkbootstrap as ttk

from ..datos import resultados
from ..widgets import Tarjeta, desplazable
from . import Pantalla


class PantallaBusquedas(Pantalla):
    titulo = "Búsquedas por día"

    def construir(self):
        from .buscar import PantallaBuscar
        from .dia import PantallaDia

        filas = resultados.leer_ofertas()
        dias = resultados.dias(filas)
        ttk.Label(self, text="Resultados de cada día", font="Titulo").pack(anchor="w")
        ttk.Label(self, text="Cada día muestra todas las ofertas que encontró la búsqueda, si te postulaste o no, y lo que postulaste ese día.",
                  bootstyle="light").pack(anchor="w", pady=(2, 12))
        if not dias:
            ttk.Label(self, text="Todavía no hay búsquedas.", font="Subtitulo").pack(pady=30)
            ttk.Button(self, text="Buscar ahora", bootstyle="success", command=lambda: self.nav.ir(PantallaBuscar)).pack()
            return

        lista = desplazable(self)
        for dia in dias:
            d = resultados.del_dia(filas, dia)
            pendientes = d["pendientes"]
            badges = [(f"{d['registradas']} encontradas", "primary")]
            if d["alto"]:
                badges.append((f"{d['alto']} con ajuste alto", "success"))
            if d["enviados"]:
                badges.append((f"{len(d['enviados'])} mails enviados", "info"))
            if d["postuladas"]:
                badges.append((f"{len(d['postuladas'])} postuladas por link", "info"))
            if d["con_mail"]:
                badges.append((f"{len(d['con_mail'])} con mail", "warning"))
            subtitulo = f"{pendientes} pendientes de revisar" if pendientes else "Nada pendiente de ese día"
            Tarjeta(lista, resultados.fecha_legible(dia), subtitulo, badges,
                    [("Revisar", "primary", lambda d=dia: self.nav.ir(PantallaDia, dia=d))]).con_separador()
