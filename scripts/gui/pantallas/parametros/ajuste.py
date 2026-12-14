"""Ajuste: cuántas palabras de tu stack tiene que nombrar el aviso para ser alto / medio."""
import ttkbootstrap as ttk

from ...datos import regex
from ...widgets import ListaEditable
from .campos import entero, numero, seccion


class Pestana(ttk.Frame):
    titulo = "Ajuste"

    def __init__(self, master, config):
        super().__init__(master)
        a = config.get("ajuste", {})
        s = seccion(self, "Tu stack o tus habilidades",
                    "Se cuentan cuántas de estas aparecen en el aviso para darle un puntaje de ajuste (alto, medio o bajo).")
        self.stack = ListaEditable(s, "Habilidades", regex.partir(a.get("stack", "")),
                                   "Una por línea: tecnologías, herramientas o conocimientos. Ej.: excel, sap, java.", alto=8)
        self.stack.pack(fill="x")
        fila = ttk.Frame(s)
        fila.pack(fill="x", pady=(12, 0))
        self.alto = numero(fila, "Ajuste alto desde", a.get("alto_desde", 4), "Cantidad de habilidades distintas que tiene que nombrar.", 1, 50)
        self.medio = numero(fila, "Ajuste medio desde", a.get("medio_desde", 2), "Menos que esto es ajuste bajo.", 1, 50)

    def errores(self):
        e = self.stack.errores()
        alto, medio = entero(self.alto, "Ajuste alto desde", e, 1, 50), entero(self.medio, "Ajuste medio desde", e, 1, 50)
        if alto is not None and medio is not None and medio > alto:
            e.append("«Ajuste medio desde» no puede ser mayor que «Ajuste alto desde».")
        return e

    def valores(self):
        return {"ajuste": {"stack": regex.unir(self.stack.get()), "alto_desde": int(self.alto.get()),
                           "medio_desde": int(self.medio.get())}}
