"""python scripts/gui  →  abre la interfaz gráfica."""
import pathlib
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

# El ejecutable de PyInstaller se llama a sí mismo para correr la búsqueda: "job-radar diario ...".
if len(sys.argv) > 1 and sys.argv[1] in ("diario", "buscar"):
    import buscar  # noqa: E402
    import diario  # noqa: E402

    script = {"diario": diario, "buscar": buscar}[sys.argv.pop(1)]
    sys.stdout.reconfigure(line_buffering=True)  # salida en vivo para la interfaz
    sys.exit(script.main())

from gui.app import main  # noqa: E402

main()
