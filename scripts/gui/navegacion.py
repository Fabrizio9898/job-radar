"""Navegación por pila: ir() abre una pantalla, volver() regresa (y la recarga con datos frescos)."""
import ttkbootstrap as ttk

from . import estilos


class Navegador(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        barra = ttk.Frame(self, padding=(estilos.PAD, 10), bootstyle="primary")
        barra.pack(fill="x")
        self.boton_volver = ttk.Button(barra, text="← Volver", bootstyle="info", command=self.volver)
        self.boton_inicio = ttk.Button(barra, text="⌂ Inicio", bootstyle="info", command=self.inicio)
        self.titulo = ttk.Label(barra, text="", font="Subtitulo", bootstyle="inverse-primary")
        self.titulo.pack(side="left")
        self.cuerpo = ttk.Frame(self)
        self.cuerpo.pack(fill="both", expand=True)
        self.pila, self.actual = [], None

    def ir(self, pantalla, **datos):
        self.pila.append((pantalla, datos))
        self._mostrar()

    def volver(self):
        if len(self.pila) > 1:
            self.pila.pop()
            self._mostrar()

    def inicio(self):
        del self.pila[1:]
        self._mostrar()

    def recargar(self):
        self._mostrar()

    def _mostrar(self):
        if self.actual is not None:
            self.actual.destroy()
        pantalla, datos = self.pila[-1]
        hay_atras = len(self.pila) > 1
        for boton in (self.boton_volver, self.boton_inicio):
            boton.pack_forget()
        if hay_atras:
            self.boton_volver.pack(side="left", padx=(0, 8), before=self.titulo)
            if len(self.pila) > 2:
                self.boton_inicio.pack(side="right")
        self.titulo.configure(text=pantalla.titulo)
        self.actual = pantalla(self.cuerpo, self, **datos)
        self.actual.pack(fill="both", expand=True)
        # Sin esto, los botones dentro de listas con scroll quedan sin pintar hasta pasarles el mouse.
        self.update_idletasks()
