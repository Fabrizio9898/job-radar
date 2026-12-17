"""Catálogo por rubro: tildar una empresa o búsqueda la suma a tus fuentes."""
import ttkbootstrap as ttk

from ...datos import catalogo
from ...widgets import desplazable


class Catalogo(ttk.Frame):
    def __init__(self, master, fuentes, al_agregar_puestos):
        super().__init__(master)
        self.cat = catalogo.leer_catalogo()
        self.marcas = {}  # (tipo, valor) -> [BooleanVar, ...] (la misma empresa puede estar en varios rubros)
        aviso = ttk.Frame(self, padding=10, bootstyle="warning")
        aviso.pack(fill="x", pady=(0, 10))
        ttk.Label(aviso, bootstyle="inverse-warning", wraplength=860, justify="left",
                  text="Importante: además de sumar fuentes de otro rubro, tenés que sumar esos puestos en "
                       "Parámetros → Filtros → «Puestos que sí» (o con el botón «Sumar puestos sugeridos» de cada rubro). "
                       "Si no, los filtros actuales los descartan.").pack(anchor="w")

        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill="both", expand=True)
        rubros = ttk.Frame(cuerpo)
        rubros.pack(side="left", fill="y", padx=(0, 12))
        self.detalle = ttk.Frame(cuerpo)
        self.detalle.pack(side="left", fill="both", expand=True)
        self.paginas = {}
        self.rubro = ttk.StringVar()
        for nombre, rubro in self.cat.items():
            items = catalogo.items_de_rubro(rubro)
            ttk.Radiobutton(rubros, text=f"{nombre} ({len(items)})", value=nombre, variable=self.rubro,
                            bootstyle="primary-outline-toolbutton", command=self._mostrar, width=34).pack(fill="x", pady=1)
            self.paginas[nombre] = self._pagina(nombre, rubro, items, fuentes, al_agregar_puestos)
        if self.cat:
            self.rubro.set(next(iter(self.cat)))
            self._mostrar()

    def _pagina(self, nombre, rubro, items, fuentes, al_agregar_puestos):
        pagina = ttk.Frame(self.detalle)
        ttk.Label(pagina, text=nombre, font="Subtitulo").pack(anchor="w")
        ttk.Label(pagina, text=rubro.get("descripcion", ""), bootstyle="light").pack(anchor="w", pady=(2, 8))
        botones = ttk.Frame(pagina)
        botones.pack(fill="x", pady=(0, 8))
        variables = []
        ttk.Button(botones, text="Activar todo el rubro", bootstyle="success-outline",
                   command=lambda: self._todas(variables, True)).pack(side="left")
        ttk.Button(botones, text="Desactivar todo", bootstyle="secondary-outline",
                   command=lambda: self._todas(variables, False)).pack(side="left", padx=6)
        if rubro.get("puestos_sugeridos"):
            ttk.Button(botones, text="Sumar puestos sugeridos a los filtros", bootstyle="warning-outline",
                       command=lambda: al_agregar_puestos(nombre, rubro["puestos_sugeridos"])).pack(side="left")
        lista = desplazable(pagina)
        tipo_actual = None
        for tipo, valor in items:
            if tipo != tipo_actual:
                nombre_tipo, que, _ = catalogo.TIPOS[tipo]
                ttk.Label(lista, text=f"{nombre_tipo} · {'empresas' if que == 'empresa' else 'búsquedas'}",
                          font="Negrita").pack(anchor="w", pady=(10, 2))
                fila, tipo_actual, columna = ttk.Frame(lista), tipo, 0
                fila.pack(fill="x")
            var = ttk.BooleanVar(value=catalogo.activo(fuentes, tipo, valor))
            var.trace_add("write", lambda *_, t=tipo, v=valor, b=var: self._sincronizar(t, v, b.get()))
            ttk.Checkbutton(fila, text=valor, variable=var, bootstyle="round-toggle").grid(
                row=columna // 4, column=columna % 4, sticky="w", padx=(0, 18), pady=3)
            columna += 1
            variables.append(var)
            self.marcas.setdefault((tipo, valor), []).append(var)
        return pagina

    def _mostrar(self):
        for pagina in self.paginas.values():
            pagina.pack_forget()
        self.paginas[self.rubro.get()].pack(fill="both", expand=True)

    def _todas(self, variables, valor):
        for var in variables:
            var.set(valor)

    def _sincronizar(self, tipo, valor, activo):
        for var in self.marcas[(tipo, valor)]:
            if var.get() != activo:
                var.set(activo)
