"""Corre scripts/diario.py en segundo plano y entrega la salida línea por línea."""
import datetime as dt
import os
import queue
import subprocess
import threading

from config import comando_script

from . import rutas


def comando(enviar=False, maximo=8, palabras="", sin_palabras="", dias=None, detalle=False):
    cmd = comando_script("diario")
    if enviar:
        cmd += ["--enviar", "--max", str(int(maximo))]
    if detalle:
        cmd.append("--detalle")
    if palabras.strip():
        cmd += ["--palabras", palabras.strip()]
    if sin_palabras.strip():
        cmd += ["--sin-palabras", sin_palabras.strip()]
    if dias:
        cmd += ["--dias", str(int(dias))]
    return cmd


class Corrida:
    """Lanza el proceso; las líneas van a `cola`. Al terminar se pone (None, código) en la cola."""

    def __init__(self, cmd, historial=None):
        self.cmd = cmd
        self.historial = historial or rutas.HISTORIAL
        self.cola = queue.Queue()
        self.proceso = None

    def iniciar(self):
        self.historial.parent.mkdir(parents=True, exist_ok=True)
        entorno = {**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}
        opciones = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
        self.proceso = subprocess.Popen(
            self.cmd, cwd=rutas.RAIZ, env=entorno, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace", **opciones)
        threading.Thread(target=self._leer, daemon=True).start()

    def _leer(self):
        with self.historial.open("a", encoding="utf-8") as log:
            log.write(f"=== {dt.datetime.now():%Y-%m-%d %H:%M:%S} === (interfaz)\n")
            for linea in self.proceso.stdout:
                log.write(linea)
                log.flush()
                self.cola.put(linea.rstrip("\n"))
        self.cola.put((None, self.proceso.wait()))

    def detener(self):
        if self.proceso and self.proceso.poll() is None:
            self.proceso.terminate()

    @property
    def corriendo(self):
        return bool(self.proceso) and self.proceso.poll() is None
