"""Mi perfil: datos personales (config.json → perfil y cv) y la cuenta de Gmail (.env)."""
import re
from tkinter import filedialog

import ttkbootstrap as ttk

from ..datos import archivos, rutas
from ..widgets import Ayuda, desplazable
from . import Pantalla

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CAMPOS = (
    ("nombre", "Nombre completo", "Firma de los mails.", True),
    ("nombre_corto", "Nombre corto", "Cómo te presentás en mensajes breves, ej. «Emi».", False),
    ("titulo", "Título profesional", "Una línea, ej. «backend dev Java/Spring Boot».", False),
    ("email", "Email", "Va como remitente y firma de los mails.", True),
    ("portfolio", "Portfolio", "Link a tu portfolio o web personal.", False),
    ("github", "GitHub / LinkedIn", "Link que se agrega en los mails.", False),
)


class PantallaPerfil(Pantalla):
    titulo = "Mi perfil"

    def construir(self):
        config = archivos.leer_config()
        perfil, cv, env = config.get("perfil", {}), config.get("cv", {}), archivos.leer_env()
        cuerpo = desplazable(self)
        self.vars = {}

        form = self._seccion(cuerpo, "Datos personales")
        for fila, (clave, texto, ayuda, obligatorio) in enumerate(CAMPOS):
            self.vars[clave] = self._campo(form, fila, texto + (" *" if obligatorio else ""), ayuda, perfil.get(clave, ""))

        form = self._seccion(cuerpo, "Currículum (PDF)")
        for fila, (idioma, texto) in enumerate((("es", "CV en español"), ("en", "CV en inglés"))):
            var = self._campo(form, fila, texto, "Se adjunta según el idioma del aviso.", cv.get(idioma, ""))
            ttk.Button(form, text="Elegir archivo…", bootstyle="secondary-outline",
                       command=lambda v=var: self._elegir(v)).grid(row=fila, column=3, padx=(6, 0))
            self.vars[f"cv_{idioma}"] = var

        form = self._seccion(cuerpo, "Envío automático por Gmail (opcional)")
        self.vars["EMAIL_USER"] = self._campo(form, 0, "Cuenta de Gmail", "La cuenta desde la que se envían los mails.",
                                              env.get("EMAIL_USER", ""))
        self.vars["EMAIL_APP_PASSWORD"] = self._campo(
            form, 1, "Clave de aplicación", "No es tu contraseña: se crea en myaccount.google.com/apppasswords.",
            env.get("EMAIL_APP_PASSWORD", ""), oculto=True)

        ttk.Button(self, text="Guardar", bootstyle="success", width=16, command=self.guardar).pack(anchor="e", pady=(12, 0))

    def _seccion(self, master, titulo):
        marco = ttk.Labelframe(master, text=f" {titulo} ", padding=14)
        marco.pack(fill="x", pady=(0, 14), padx=(0, 12))
        marco.columnconfigure(2, weight=1)
        return marco

    def _campo(self, form, fila, texto, ayuda, valor, oculto=False):
        ttk.Label(form, text=texto, font="Negrita").grid(row=fila, column=0, sticky="w", pady=5)
        Ayuda(form, ayuda).grid(row=fila, column=1, padx=6)
        var = ttk.StringVar(value=valor)
        entrada = ttk.Entry(form, textvariable=var, show="•" if oculto else "")
        entrada.grid(row=fila, column=2, sticky="ew", pady=5)
        if oculto:
            ver = ttk.BooleanVar(value=False)
            ttk.Checkbutton(form, text="Mostrar", variable=ver, bootstyle="round-toggle",
                            command=lambda: entrada.configure(show="" if ver.get() else "•")).grid(row=fila, column=3, padx=(6, 0))
        return var

    def _elegir(self, var):
        ruta = filedialog.askopenfilename(parent=self, title="Elegí tu CV", initialdir=rutas.RAIZ,
                                          filetypes=[("PDF", "*.pdf"), ("Todos", "*.*")])
        if ruta:
            var.set(ruta)

    def guardar(self):
        v = {k: var.get().strip() for k, var in self.vars.items()}
        errores = [f"«{t}» es obligatorio." for c, t, _, o in CAMPOS if o and not v[c]]
        for clave, texto in (("email", "Email"), ("EMAIL_USER", "Cuenta de Gmail")):
            if v[clave] and not EMAIL.match(v[clave]):
                errores.append(f"«{texto}» no parece un mail válido.")
        if errores:
            ttk.Messagebox.show_error("\n".join(errores), "Revisá el formulario", parent=self)
            return
        archivos.guardar_config({"perfil": {c: v[c] for c, *_ in CAMPOS},
                                 "cv": {"es": v["cv_es"], "en": v["cv_en"]}})
        archivos.guardar_env({"EMAIL_USER": v["EMAIL_USER"], "EMAIL_APP_PASSWORD": v["EMAIL_APP_PASSWORD"]})
        ttk.Messagebox.show_info("Se guardaron tus datos en config.json y .env.", "Perfil guardado", parent=self)
