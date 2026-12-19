"""Mails: asunto y cuerpo de las postulaciones por mail, en español e inglés."""
import ttkbootstrap as ttk

from .campos import seccion, texto, variables_invalidas

VARIABLES = ("nombre", "nombre_corto", "titulo", "email", "portfolio", "github", "puesto", "empresa")


class Pestana(ttk.Frame):
    titulo = "Mails"

    def __init__(self, master, config):
        super().__init__(master)
        m = config.get("mail", {})
        self.campos = {}
        for idioma, nombre in (("es", "español"), ("en", "inglés")):
            s = seccion(self, f"Mail en {nombre}", "Podés usar: " + ", ".join("{" + v + "}" for v in VARIABLES))
            self.campos[f"asunto_{idioma}"] = texto(s, "Asunto", m.get(f"asunto_{idioma}", ""))
            self.campos[f"cuerpo_{idioma}"] = texto(s, "Cuerpo", m.get(f"cuerpo_{idioma}", ""), alto=9)

    def errores(self):
        e = []
        for clave, campo in self.campos.items():
            if not campo.get().strip():
                e.append(f"Mails: «{clave.replace('_', ' ')}» no puede quedar vacío (se usa al armar cada mail).")
            elif malas := variables_invalidas(campo.get(), VARIABLES):
                e.append(f"Mails: en «{clave.replace('_', ' ')}», {', '.join(sorted(malas))} no existe.")
        return e

    def valores(self):
        return {"mail": {clave: campo.get().strip() for clave, campo in self.campos.items()}}
