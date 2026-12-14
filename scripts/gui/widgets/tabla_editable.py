"""Tabla de dos columnas (nombre + palabras que lo detectan) con agregar / quitar / editar."""
import ttkbootstrap as ttk

from ..datos import regex
from .ayuda import etiqueta


class TablaEditable(ttk.Frame):
    def __init__(self, master, titulo, filas=(), columnas=("Nombre", "Palabras que lo detectan"), ayuda=None, alto=6):
        super().__init__(master)
        self.titulo, self.columnas = titulo, columnas
        etiqueta(self, titulo, ayuda).pack(anchor="w")
        self.tabla = ttk.Treeview(self, columns=("a", "b"), show="headings", height=alto, selectmode="browse")
        for col, texto, ancho in (("a", columnas[0], 180), ("b", columnas[1], 420)):
            self.tabla.heading(col, text=texto, anchor="w")
            self.tabla.column(col, width=ancho, stretch=col == "b")
        self.tabla.pack(fill="x", pady=(4, 0))
        self.tabla.bind("<Double-Button-1>", self._editar)

        abajo = ttk.Frame(self)
        abajo.pack(fill="x", pady=4)
        self.nombre, self.patron = ttk.Entry(abajo, width=22), ttk.Entry(abajo)
        self.nombre.pack(side="left")
        self.patron.pack(side="left", fill="x", expand=True, padx=(6, 0))
        self.patron.bind("<Return>", lambda e: self._agregar())
        ttk.Button(abajo, text="Agregar", bootstyle="success", command=self._agregar).pack(side="left", padx=(6, 0))
        ttk.Button(abajo, text="Quitar", bootstyle="danger-outline", command=self._quitar).pack(side="left", padx=(6, 0))
        self.set(filas)

    def _agregar(self):
        nombre, patron = self.nombre.get().strip(), self.patron.get().strip()
        if not nombre:
            return
        self.tabla.insert("", "end", values=(nombre, patron or regex.termino_seguro(nombre.lower())))
        self.nombre.delete(0, "end")
        self.patron.delete(0, "end")
        self.nombre.focus_set()

    def _quitar(self):
        for item in self.tabla.selection():
            self.tabla.delete(item)

    def _editar(self, _evento):
        for item in self.tabla.selection():
            nombre, patron = self.tabla.item(item, "values")
            self.nombre.delete(0, "end")
            self.nombre.insert(0, nombre)
            self.patron.delete(0, "end")
            self.patron.insert(0, patron)
            self.tabla.delete(item)

    def get(self):
        if self.nombre.get().strip():
            self._agregar()
        return [list(self.tabla.item(i, "values")) for i in self.tabla.get_children()]

    def set(self, filas):
        self.tabla.delete(*self.tabla.get_children())
        for nombre, patron in filas:
            self.tabla.insert("", "end", values=(nombre, patron))

    def errores(self):
        return [f"«{self.titulo}»: las palabras de «{n}» {e}." for n, p in self.get() if (e := regex.error_de(p))]
