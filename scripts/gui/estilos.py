"""Tema, fuentes y colores compartidos."""
import tkinter.font as tkfont

TEMA = "darkly"
AJUSTE = {"alto": ("Ajuste alto", "success"), "medio": ("Ajuste medio", "warning"), "bajo": ("Ajuste bajo", "secondary")}
PAD = 16
_fuentes = []  # Tk borra una fuente con nombre cuando Python libera el objeto: hay que retenerlas


def configurar(raiz):
    """Crea las fuentes con nombre ('Titulo', 'Subtitulo', 'Negrita', 'Chica') sobre la fuente del sistema."""
    base = tkfont.nametofont("TkDefaultFont")
    familia, tam = base.actual("family"), abs(base.actual("size")) or 10
    for nombre, tamano, peso in (("Titulo", tam + 10, "bold"), ("Subtitulo", tam + 3, "bold"),
                                 ("Negrita", tam, "bold"), ("Chica", max(tam - 1, 8), "normal"),
                                 ("Icono", tam + 18, "normal")):
        if nombre in tkfont.names(raiz):
            tkfont.nametofont(nombre).configure(family=familia, size=tamano, weight=peso)
        else:
            _fuentes.append(tkfont.Font(raiz, name=nombre, family=familia, size=tamano, weight=peso))
