"""Lista de términos con agregar / quitar / editar. Reemplaza escribir 'a|b|c' a mano."""

import ttkbootstrap as ttk

from ..datos import regex
from .ayuda import etiqueta


class ListaEditable(ttk.Frame):
    """`literal=True` toma el texto tal cual (listas comunes); si no, protege lo que no sea regex válida."""

    def __init__(self, master, titulo, valores=(), ayuda=None, obligatorio=False, alto=5, literal=False):
        super().__init__(master)
        self.titulo, self.obligatorio, self.literal = titulo, obligatorio, literal
        etiqueta(self, titulo, ayuda, obligatorio).pack(anchor="w")
        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill="x", pady=(4, 0))
        self.lista = ttk.Listbox(cuerpo, height=alto, activestyle="none", exportselection=False)
        barra = ttk.Scrollbar(cuerpo, command=self.lista.yview)
        self.lista.configure(yscrollcommand=barra.set)
        self.lista.pack(side="left", fill="both", expand=True)
        barra.pack(side="left", fill="y")
        self.lista.bind("<Double-Button-1>", self._editar)
        self.lista.bind("<Delete>", lambda e: self._quitar())

        abajo = ttk.Frame(self)
        abajo.pack(fill="x", pady=4)
        self.entrada = ttk.Entry(abajo)
        self.entrada.pack(side="left", fill="x", expand=True)
        self.entrada.bind("<Return>", lambda e: self._agregar())
        ttk.Button(abajo, text="Agregar", bootstyle="success", command=self._agregar).pack(side="left", padx=(6, 0))
        ttk.Button(abajo, text="Quitar", bootstyle="danger-outline", command=self._quitar).pack(side="left", padx=(6, 0))
        self.set(valores)

    def _agregar(self):
        texto = self.entrada.get().strip()
        if not texto:
            return
        self.lista.insert("end", texto if self.literal else regex.termino_seguro(texto))
        self.lista.see("end")
        self.entrada.delete(0, "end")

    def _quitar(self):
        for i in reversed(self.lista.curselection()):
            self.lista.delete(i)

    def _editar(self, _evento):
        sel = self.lista.curselection()
        if sel:
            self.entrada.delete(0, "end")
            self.entrada.insert(0, self.lista.get(sel[0]))
            self.lista.delete(sel[0])
            self.entrada.focus_set()

    def get(self):
        pendiente = self.entrada.get().strip()  # si escribió algo y no tocó "Agregar", también cuenta
        if pendiente:
            self._agregar()
        return list(self.lista.get(0, "end"))

    def set(self, valores):
        self.lista.delete(0, "end")
        for v in valores:
            self.lista.insert("end", v)

    def errores(self):
        valores = self.get()
        if self.obligatorio and not valores:
            return [f"«{self.titulo}» no puede quedar vacía."]
        if self.literal:
            return []
        return [f"«{self.titulo}»: el término «{v}» {e}." for v in valores if (e := regex.error_de(v))]
