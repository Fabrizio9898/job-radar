"""Proyectos: el agente elige el más parecido a cada aviso para mencionarlo."""
import ttkbootstrap as ttk

from ...datos import regex
from .campos import seccion


def _bilingue(valor):
    return valor if isinstance(valor, dict) else {"es": valor or "", "en": valor or ""}


CAMPOS = (("nombre_es", "Nombre (español)"), ("nombre_en", "Nombre (inglés)"),
          ("palabras", "Palabras del aviso que lo vuelven relevante (separadas con |)"),
          ("corto_es", "Nombre corto (español)"), ("corto_en", "Nombre corto (inglés)"))


class Pestana(ttk.Frame):
    titulo = "Proyectos"

    def __init__(self, master, config):
        super().__init__(master)
        self.proyectos = []
        for nombre, patron, corto in config.get("agente", {}).get("proyectos", []):
            n, c = _bilingue(nombre), _bilingue(corto)
            self.proyectos.append({"nombre_es": n.get("es", ""), "nombre_en": n.get("en", ""), "palabras": patron,
                                   "corto_es": c.get("es", ""), "corto_en": c.get("en", "")})
        s = seccion(self, "Tus proyectos", "Elegí uno para editarlo, o completá el formulario y tocá «Agregar como nuevo».")
        self.tabla = ttk.Treeview(s, columns=("n", "p"), show="headings", height=7, selectmode="browse")
        self.tabla.heading("n", text="Proyecto", anchor="w")
        self.tabla.heading("p", text="Palabras", anchor="w")
        self.tabla.column("n", width=320)
        self.tabla.column("p", width=420)
        self.tabla.pack(fill="x")
        self.tabla.bind("<<TreeviewSelect>>", self._cargar)

        form = ttk.Frame(s)
        form.pack(fill="x", pady=(12, 0))
        form.columnconfigure(1, weight=1)
        self.vars = {}
        for fila, (clave, texto) in enumerate(CAMPOS):
            ttk.Label(form, text=texto).grid(row=fila, column=0, sticky="w", pady=3, padx=(0, 10))
            self.vars[clave] = ttk.StringVar()
            ttk.Entry(form, textvariable=self.vars[clave]).grid(row=fila, column=1, sticky="ew", pady=3)
        botones = ttk.Frame(s)
        botones.pack(fill="x", pady=(8, 0))
        ttk.Button(botones, text="Guardar cambios del proyecto", bootstyle="primary", command=self._actualizar).pack(side="left")
        ttk.Button(botones, text="Agregar como nuevo", bootstyle="success", command=self._agregar).pack(side="left", padx=6)
        ttk.Button(botones, text="Quitar", bootstyle="danger-outline", command=self._quitar).pack(side="left")
        self._dibujar()

    def _dibujar(self):
        self.tabla.delete(*self.tabla.get_children())
        for i, p in enumerate(self.proyectos):
            self.tabla.insert("", "end", iid=str(i), values=(p["nombre_es"], p["palabras"]))

    def _seleccion(self):
        sel = self.tabla.selection()
        return int(sel[0]) if sel else None

    def _cargar(self, _evento=None):
        i = self._seleccion()
        if i is not None:
            for clave, var in self.vars.items():
                var.set(self.proyectos[i][clave])

    def _formulario(self):
        return {clave: var.get().strip() for clave, var in self.vars.items()}

    def _actualizar(self):
        i = self._seleccion()
        if i is None:
            return self._agregar()
        self.proyectos[i] = self._formulario()
        self._dibujar()

    def _agregar(self):
        datos = self._formulario()
        if datos["nombre_es"] or datos["nombre_en"]:
            self.proyectos.append(datos)
            self._dibujar()

    def _quitar(self):
        i = self._seleccion()
        if i is not None:
            del self.proyectos[i]
            self._dibujar()
            for var in self.vars.values():
                var.set("")

    def errores(self):
        return [f"Proyecto «{p['nombre_es'] or p['nombre_en']}»: las palabras {e}."
                for p in self.proyectos if (e := regex.error_de(p["palabras"]))]

    def valores(self):
        proyectos = [[{"es": p["nombre_es"], "en": p["nombre_en"]}, p["palabras"],
                      {"es": p["corto_es"] or p["nombre_es"], "en": p["corto_en"] or p["nombre_en"]}] for p in self.proyectos]
        return {"agente": {"proyectos": proyectos}}
