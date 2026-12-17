"""Agente: qué sabés, qué no, y las plantillas de los textos de postulación."""
import ttkbootstrap as ttk

from ...widgets import TablaEditable
from .campos import seccion, texto, variables_invalidas

VARIABLES = ("nombre", "nombre_corto", "titulo", "email", "portfolio", "github", "puesto", "empresa", "stack", "proyecto", "corto")
AYUDA_VARIABLES = "Podés usar: " + ", ".join("{" + v + "}" for v in VARIABLES)


def _bilingue(valor):
    return valor if isinstance(valor, dict) else {"es": valor or "", "en": valor or ""}


class Pestana(ttk.Frame):
    titulo = "Agente"

    def __init__(self, master, config):
        super().__init__(master)
        ag = config.get("agente", {})
        s = seccion(self, "Lo que sabés y lo que no",
                    "El agente (agente.py) compara cada aviso con estas listas para redactar tu postulación.")
        self.stack = TablaEditable(s, "Lo que sabés", ag.get("stack", []), ayuda="Nombre a mostrar y palabras que lo detectan en el aviso.")
        self.brecha = TablaEditable(s, "Lo que todavía no sabés", ag.get("brecha", []), alto=4)
        self.stack.pack(fill="x", pady=(0, 10))
        self.brecha.pack(fill="x")

        s = seccion(self, "Textos por defecto", "Se usan cuando el aviso no coincide con nada de tu stack ni tus proyectos.")
        self.defectos = {}
        for clave, nombre in (("stack_defecto", "Stack por defecto"), ("proyecto_defecto", "Proyecto por defecto")):
            valor = _bilingue(ag.get(clave))
            for idioma, sufijo in (("es", "español"), ("en", "inglés")):
                self.defectos[(clave, idioma)] = texto(s, f"{nombre} ({sufijo})", valor.get(idioma, ""))

        s = seccion(self, "Plantillas", AYUDA_VARIABLES)
        self.plantillas = {}
        for clave, nombre, alto in (("pitch_es", "Párrafo de postulación (español)", 4), ("pitch_en", "Párrafo de postulación (inglés)", 4),
                                    ("mensaje_es", "Mensaje corto de LinkedIn (español, ≤200 caracteres)", 2),
                                    ("mensaje_en", "Mensaje corto de LinkedIn (inglés, ≤200 caracteres)", 2)):
            self.plantillas[clave] = texto(s, nombre, ag.get(clave, ""), alto=alto)

    def errores(self):
        e = self.stack.errores() + self.brecha.errores()
        for clave, campo in self.plantillas.items():
            if malas := variables_invalidas(campo.get(), VARIABLES):
                e.append(f"Plantilla «{clave}»: {', '.join(sorted(malas))} no existe.")
        return e

    def valores(self):
        agente = {"stack": self.stack.get(), "brecha": self.brecha.get()}
        for (clave, idioma), var in self.defectos.items():
            agente.setdefault(clave, {})[idioma] = var.get().strip()
        agente |= {clave: campo.get().strip() for clave, campo in self.plantillas.items()}
        return {"agente": agente}
