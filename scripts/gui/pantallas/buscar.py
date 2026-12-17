"""Buscar ahora: corre diario.py y muestra la salida en vivo."""
import datetime as dt
import queue

import ttkbootstrap as ttk

from ..datos import archivos, ejecucion
from ..widgets import Ayuda
from . import Pantalla

# La búsqueda sigue aunque se cambie de pantalla; al volver, se retoma su salida.
_corrida = None


class PantallaBuscar(Pantalla):
    titulo = "Buscar ahora"

    def construir(self):
        ttk.Label(self, text="Buscar ofertas nuevas", font="Titulo").pack(anchor="w")
        ttk.Label(self, text="Revisa todas tus fuentes, descarta lo que no coincide con tus filtros y registra lo nuevo. "
                             "Tarda unos minutos.", bootstyle="light").pack(anchor="w", pady=(2, 12))

        opciones = ttk.Labelframe(self, text=" Opciones de esta búsqueda ", padding=14)
        opciones.pack(fill="x")
        fila = ttk.Frame(opciones)
        fila.pack(fill="x")
        hay_gmail = all(archivos.leer_env().get(k) for k in ("EMAIL_USER", "EMAIL_APP_PASSWORD"))
        self.enviar = ttk.BooleanVar(value=False)
        ttk.Checkbutton(fila, text="Enviar los mails automáticamente", variable=self.enviar, bootstyle="round-toggle",
                        state="normal" if hay_gmail else "disabled").pack(side="left")
        Ayuda(fila, "Solo a ofertas con ajuste alto o medio que traen un mail de contacto. Sin esto quedan como borradores "
                    "para que los revises." + ("" if hay_gmail else " Para activarlo, cargá tu Gmail en Mi perfil.")).pack(side="left", padx=6)
        ttk.Label(fila, text="Máximo de mails:").pack(side="left", padx=(24, 6))
        self.maximo = ttk.StringVar(value="8")
        ttk.Spinbox(fila, from_=1, to=50, textvariable=self.maximo, width=5).pack(side="left")
        self.detalle = ttk.BooleanVar(value=True)
        ttk.Checkbutton(fila, text="Mostrar el detalle de cada fuente", variable=self.detalle,
                        bootstyle="round-toggle").pack(side="left", padx=(24, 0))

        fila = ttk.Frame(opciones)
        fila.pack(fill="x", pady=(10, 0))
        ttk.Label(fila, text="Solo con estas palabras:").pack(side="left")
        self.palabras = ttk.StringVar()
        ttk.Entry(fila, textvariable=self.palabras, width=24).pack(side="left", padx=6)
        Ayuda(fila, "Opcional. Separadas con coma: alcanza con una. Ej.: java, spring").pack(side="left")
        ttk.Label(fila, text="Sin estas palabras:").pack(side="left", padx=(18, 0))
        self.sin_palabras = ttk.StringVar()
        ttk.Entry(fila, textvariable=self.sin_palabras, width=20).pack(side="left", padx=6)
        ttk.Label(fila, text="Últimos días:").pack(side="left", padx=(18, 6))
        self.dias = ttk.StringVar()
        ttk.Spinbox(fila, from_=1, to=365, textvariable=self.dias, width=5).pack(side="left")

        botones = ttk.Frame(self)
        botones.pack(fill="x", pady=12)
        self.boton = ttk.Button(botones, text="🔎  Buscar", bootstyle="success", width=16, command=self.buscar)
        self.boton.pack(side="left")
        self.boton_detener = ttk.Button(botones, text="Detener", bootstyle="danger-outline", command=self.detener, state="disabled")
        self.boton_detener.pack(side="left", padx=6)
        self.boton_resultados = ttk.Button(botones, text="Ver resultados de hoy →", bootstyle="primary", command=self.ver_hoy)
        self.estado = ttk.Label(botones, text="", bootstyle="light")
        self.estado.pack(side="left", padx=12)
        self.progreso = ttk.Progressbar(self, mode="indeterminate", bootstyle="success-striped")
        self.progreso.pack(fill="x")
        self.salida = ttk.ScrolledText(self, height=16, wrap="word", auto_hide=True, font="TkFixedFont")
        self.salida.pack(fill="both", expand=True, pady=(8, 0))
        if _corrida and _corrida.corriendo:
            self.salida.insert("end", "(Búsqueda en curso, iniciada antes de entrar a esta pantalla)\n")
            self._en_curso()

    @property
    def corrida(self):
        return _corrida

    def buscar(self):
        try:
            dias = int(self.dias.get()) if self.dias.get().strip() else None
            maximo = int(self.maximo.get() or 8)
        except ValueError:
            ttk.Messagebox.show_error("«Últimos días» y «Máximo de mails» tienen que ser números.", "Revisá las opciones", parent=self)
            return
        cmd = ejecucion.comando(self.enviar.get(), maximo, self.palabras.get(), self.sin_palabras.get(), dias, self.detalle.get())
        self.salida.delete("1.0", "end")
        self.boton_resultados.pack_forget()
        global _corrida
        _corrida = ejecucion.Corrida(cmd)
        try:
            _corrida.iniciar()
        except OSError as error:
            ttk.Messagebox.show_error(f"No se pudo iniciar la búsqueda: {error}", "Error", parent=self)
            return
        self._en_curso()

    def _en_curso(self):
        self.boton.configure(state="disabled")
        self.boton_detener.configure(state="normal")
        self.estado.configure(text="Buscando…")
        self.progreso.start(12)
        self.after(150, self._leer)

    def _leer(self):
        if not self.winfo_exists():
            return
        try:
            while True:
                linea = self.corrida.cola.get_nowait()
                if isinstance(linea, tuple):
                    return self._terminar(linea[1])
                self.salida.insert("end", linea + "\n")
                self.salida.see("end")
        except queue.Empty:
            pass
        self.after(150, self._leer)

    def _terminar(self, codigo):
        self.progreso.stop()
        self.boton.configure(state="normal")
        self.boton_detener.configure(state="disabled")
        if codigo == 0:
            self.estado.configure(text="Búsqueda terminada.", bootstyle="success")
            self.boton_resultados.pack(side="left", after=self.boton_detener)
        else:
            self.estado.configure(text=f"La búsqueda terminó con errores (código {codigo}). Mirá el detalle abajo.", bootstyle="danger")

    def detener(self):
        if self.corrida:
            self.corrida.detener()

    def ver_hoy(self):
        from .dia import PantallaDia
        self.nav.ir(PantallaDia, dia=dt.date.today().isoformat())
