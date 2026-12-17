"""Ícono ⓘ con explicación al pasar el mouse, y etiquetas de formulario con ayuda."""
import ttkbootstrap as ttk


class Ayuda(ttk.Label):
    def __init__(self, master, texto):
        super().__init__(master, text="ⓘ", bootstyle="info", cursor="question_arrow")
        ttk.ToolTip(self, text=texto, wraplength=380, bootstyle="light")


def etiqueta(master, texto, ayuda=None, obligatorio=False):
    """Frame con 'Texto *' y el ⓘ al lado, para poner arriba de un campo."""
    fila = ttk.Frame(master)
    ttk.Label(fila, text=texto + (" *" if obligatorio else ""), font="Negrita").pack(side="left")
    if ayuda:
        Ayuda(fila, ayuda).pack(side="left", padx=6)
    return fila
