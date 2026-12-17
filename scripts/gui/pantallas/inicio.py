"""Inicio: resumen y accesos a cada sección."""
import ttkbootstrap as ttk

from ..datos import resultados
from . import Pantalla


class PantallaInicio(Pantalla):
    titulo = "job-radar"

    def construir(self):
        from .buscar import PantallaBuscar
        from .busquedas import PantallaBusquedas
        from .fuentes import PantallaFuentes
        from .parametros import PantallaParametros
        from .perfil import PantallaPerfil

        filas = resultados.leer_ofertas()
        r = resultados.resumen_general(filas)
        ttk.Label(self, text="Tu búsqueda laboral", font="Titulo").pack(anchor="w")
        ultima = resultados.ultima_corrida()
        ttk.Label(self, text=f"Última búsqueda: {ultima}" if ultima else "Todavía no corriste ninguna búsqueda.",
                  bootstyle="light").pack(anchor="w", pady=(2, 12))

        numeros = ttk.Frame(self)
        numeros.pack(fill="x", pady=(0, 16))
        for texto, valor, estilo in (("Pendientes de revisar", r["cola"], "primary"), ("Con ajuste alto", r["alto"], "success"),
                                     ("Postuladas", r["aplicadas"], "info"), ("Registradas en total", r["total"], "secondary")):
            caja = ttk.Frame(numeros, padding=12, bootstyle=estilo)
            caja.pack(side="left", fill="x", expand=True, padx=(0, 10))
            ttk.Label(caja, text=str(valor), font="Titulo", bootstyle=f"inverse-{estilo}").pack(anchor="w")
            ttk.Label(caja, text=texto, bootstyle=f"inverse-{estilo}").pack(anchor="w")

        accesos = [
            ("🔎", "Buscar ahora", "Corre la búsqueda en todas tus fuentes y registra las ofertas nuevas.", PantallaBuscar, "success"),
            ("📅", "Búsquedas", "Los resultados de cada día: mails enviados, postulaciones y ofertas para aplicar.", PantallaBusquedas, "primary"),
            ("👤", "Mi perfil", "Tu nombre, mail, links, CV y la cuenta de Gmail para enviar postulaciones.", PantallaPerfil, "primary"),
            ("⚙", "Parámetros de búsqueda", "Qué puestos sí y cuáles no, ubicación, años de experiencia, textos de los mails.", PantallaParametros, "primary"),
            ("🏢", "Fuentes", "Empresas y bolsas de empleo donde se busca, con un catálogo por rubro.", PantallaFuentes, "primary"),
        ]
        grilla = ttk.Frame(self)
        grilla.pack(fill="both", expand=True)
        for i, (icono, titulo, texto, pantalla, estilo) in enumerate(accesos):
            tarjeta = ttk.Labelframe(grilla, text="", padding=16, bootstyle=estilo)
            tarjeta.grid(row=i // 3, column=i % 3, sticky="nsew", padx=6, pady=6)
            ttk.Label(tarjeta, text=icono, font="Icono").pack(anchor="w")
            ttk.Label(tarjeta, text=titulo, font="Subtitulo").pack(anchor="w", pady=(4, 2))
            ttk.Label(tarjeta, text=texto, wraplength=280, justify="left", bootstyle="light").pack(anchor="w", fill="x")
            ttk.Button(tarjeta, text="Abrir", bootstyle=estilo,
                       command=lambda p=pantalla: self.nav.ir(p)).pack(anchor="e", side="bottom", pady=(10, 0))
        for c in range(3):
            grilla.columnconfigure(c, weight=1, uniform="col")
