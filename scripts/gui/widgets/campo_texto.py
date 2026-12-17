"""Texto multilínea con get()/set() simples."""
import ttkbootstrap as ttk


class CampoTexto(ttk.Frame):
    def __init__(self, master, alto=5, valor=""):
        super().__init__(master)
        self.texto = ttk.Text(self, height=alto, wrap="word", undo=True)
        barra = ttk.Scrollbar(self, command=self.texto.yview)
        self.texto.configure(yscrollcommand=barra.set)
        self.texto.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.set(valor)

    def get(self):
        return self.texto.get("1.0", "end-1c")

    def set(self, valor):
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", valor or "")
