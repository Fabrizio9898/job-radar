"""Filtros: los únicos parámetros obligatorios para buscar."""
import ttkbootstrap as ttk

from ...datos import regex
from ...widgets import ListaEditable, etiqueta
from .campos import entero, numero, seccion

SENIORITY = ["0 · Sin mínimo", "1 · Sin experiencia", "2 · Junior", "3 · Semi Senior", "4 · Senior", "5 · Expert"]
AYUDA_LISTA = ("Cada línea es una palabra o parte de palabra. Alcanza con que aparezca una. "
               "Doble clic en una línea para editarla.")


class Pestana(ttk.Frame):
    titulo = "Filtros *"

    def __init__(self, master, config):
        super().__init__(master)
        f = config.get("filtros", {})
        self.pais = ttk.StringVar(value=config.get("pais", ""))

        s = seccion(self, "Puesto", "Se busca en el título del aviso.")
        self.listas = {
            "puesto_si": ListaEditable(s, "Puestos que sí", regex.partir(f.get("puesto_si", "")), AYUDA_LISTA + " Ej.: develop, analista, contador.", True),
            "puesto_no": ListaEditable(s, "Puestos que no (seniority, lenguajes o roles que no buscás)", regex.partir(f.get("puesto_no", "")),
                                       "Si el título dice alguna de estas, se descarta. Ej.: senior, manager, ventas.", True),
        }
        s = seccion(self, "Ubicación", "Se busca en la ubicación y el principio de la descripción.")
        fila = ttk.Frame(s)
        fila.pack(fill="x", pady=(0, 8))
        etiqueta(fila, "País", "Se usa para filtrar Get on Board e Himalayas.", True).pack(side="left")
        ttk.Entry(fila, textvariable=self.pais, width=30).pack(side="left", padx=8)
        self.listas |= {
            "lugar_si": ListaEditable(s, "Lugares que sí (tu región)", regex.partir(f.get("lugar_si", "")), AYUDA_LISTA, True, 4),
            "lugar_global": ListaEditable(s, "Palabras de «remoto desde cualquier lugar»", regex.partir(f.get("lugar_global", "")),
                                          "Ej.: worldwide, anywhere. Si la ubicación dice esto, pasa aunque no nombre tu región.", True, 3),
            "lugar_no": ListaEditable(s, "Lugares excluidos", regex.partir(f.get("lugar_no", "")),
                                      "Ej.: us only, europe only. Si aparece, se descarta.", True, 3),
        }

        s = seccion(self, "Experiencia y antigüedad")
        fila = ttk.Frame(s)
        fila.pack(fill="x")
        self.anos_min = numero(fila, "Años mínimos", f.get("anos_minimos", 0), "Descarta avisos que piden menos años. Si el aviso no dice, pasa.", 0, 30, True)
        self.anos_max = numero(fila, "Años máximos", f.get("anos_maximos", 5), "Descarta avisos que piden más años.", 0, 30, True)
        self.dias = numero(fila, "Antigüedad máxima (días)", f.get("antiguedad_maxima_dias", 60), "Descarta avisos publicados hace más días.", 1, 365, True)
        fila = ttk.Frame(s)
        fila.pack(fill="x", pady=(12, 0))
        self.seniority = {}
        for clave, texto, defecto in (("getonbrd_seniority_min", "Nivel mínimo en Get on Board", 0), ("getonbrd_seniority_max", "Nivel máximo en Get on Board", 3)):
            caja = ttk.Frame(fila)
            caja.pack(side="left", padx=(0, 28))
            etiqueta(caja, texto, "Get on Board clasifica cada aviso por nivel.", True).pack(anchor="w")
            combo = ttk.Combobox(caja, values=SENIORITY, state="readonly", width=20)
            combo.current(min(int(f.get(clave, defecto) or 0), 5))
            combo.pack(anchor="w", pady=(4, 0))
            self.seniority[clave] = combo

        s = seccion(self, "Palabras clave (opcional)", "Se buscan en el título y la descripción. Dejalas vacías para no filtrar por palabras.")
        grupos = f.get("palabras_si") or []
        self.palabras_si = ListaEditable(s, "Tienen que aparecer TODAS estas líneas", [grupos] if isinstance(grupos, str) else grupos,
                                         "Cada línea es un requisito. Dentro de una línea podés poner alternativas separadas con | (ej.: java|kotlin).", alto=3)
        self.palabras_no = ListaEditable(s, "Si aparece alguna, se descarta", regex.partir(f.get("palabras_no", "")), alto=3)
        self.rocketship = ListaEditable(s, "Regiones de Remote Rocketship", f.get("rocketship_lugares", []),
                                        "Tal como aparecen en sus links, ej.: argentina, latin-america.", alto=2, literal=True)
        for w in (*self.listas.values(), self.palabras_si, self.palabras_no, self.rocketship):
            w.pack(fill="x", pady=(0, 10))

    def errores(self):
        e = [] if self.pais.get().strip() else ["«País» no puede quedar vacío."]
        for lista in (*self.listas.values(), self.palabras_si, self.palabras_no, self.rocketship):
            e += lista.errores()
        minimo, maximo = entero(self.anos_min, "Años mínimos", e, 0, 30), entero(self.anos_max, "Años máximos", e, 0, 30)
        entero(self.dias, "Antigüedad máxima", e, 1, 365)
        if minimo is not None and maximo is not None and minimo > maximo:
            e.append("«Años mínimos» no puede ser mayor que «Años máximos».")
        if self.seniority["getonbrd_seniority_min"].current() > self.seniority["getonbrd_seniority_max"].current():
            e.append("El nivel mínimo de Get on Board no puede ser mayor que el máximo.")
        return e

    def valores(self):
        filtros = {clave: regex.unir(lista.get()) for clave, lista in self.listas.items()}
        filtros |= {
            "anos_minimos": int(self.anos_min.get()), "anos_maximos": int(self.anos_max.get()),
            "antiguedad_maxima_dias": int(self.dias.get()),
            "palabras_si": self.palabras_si.get(), "palabras_no": regex.unir(self.palabras_no.get()),
            "rocketship_lugares": self.rocketship.get(),
        }
        filtros |= {clave: combo.current() for clave, combo in self.seniority.items()}
        return {"pais": self.pais.get().strip(), "filtros": filtros}
