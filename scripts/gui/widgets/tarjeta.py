"""Item de lista: título, subtítulo, etiquetas de color y botones a la derecha."""
import ttkbootstrap as ttk


class Tarjeta(ttk.Frame):
    def __init__(self, master, titulo, subtitulo="", badges=(), botones=(), ancho_texto=640):
        super().__init__(master, padding=(12, 10))
        derecha = ttk.Frame(self)
        derecha.pack(side="right", padx=(12, 0))
        for texto, estilo, comando in botones:
            ttk.Button(derecha, text=texto, bootstyle=estilo, command=comando).pack(side="left", padx=3)

        izquierda = ttk.Frame(self)
        izquierda.pack(side="left", fill="x", expand=True)
        ttk.Label(izquierda, text=titulo, font="Subtitulo", wraplength=ancho_texto, justify="left").pack(anchor="w")
        if subtitulo:
            ttk.Label(izquierda, text=subtitulo, bootstyle="light", wraplength=ancho_texto,
                      justify="left").pack(anchor="w", pady=(2, 0))
        if badges:
            fila = ttk.Frame(izquierda)
            fila.pack(anchor="w", pady=(6, 0))
            for texto, estilo in badges:
                ttk.Label(fila, text=f" {texto} ", bootstyle=f"inverse-{estilo}", font="Chica").pack(side="left", padx=(0, 6))

    def con_separador(self, **pack):
        """Empaqueta la tarjeta con una línea debajo."""
        self.pack(fill="x", **pack)
        ttk.Separator(self.master).pack(fill="x", padx=12)
        return self
