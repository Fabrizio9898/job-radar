"""Lógica de la interfaz sin Tk: archivos, regex, resultados, catálogo y ejecución. Se puede probar sin pantalla."""
import pathlib
import sys

# Los módulos de scripts/ (ofertas.py) se importan como en el resto del proyecto.
_SCRIPTS = str(pathlib.Path(__file__).resolve().parents[2])
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)
