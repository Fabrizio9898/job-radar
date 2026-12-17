# Ejecutable de job-radar con doble clic:  pyinstaller job-radar.spec
# Queda en la raíz del proyecto (job-radar o job-radar.exe): lee config.json, fuentes.json, ofertas.csv... de su carpeta.
from PyInstaller.utils.hooks import collect_all, collect_data_files

datas, binarios, ocultos = collect_all("ttkbootstrap")
# Archivos de datos que scrapling y sus dependencias leen al buscar.
for paquete in ("scrapling", "browserforge", "apify_fingerprint_datapoints", "tld"):
    datas += collect_data_files(paquete)

a = Analysis(
    ["scripts/gui/__main__.py"],
    pathex=["scripts"],
    binaries=binarios,
    datas=datas,
    hiddenimports=ocultos + ["PIL._tkinter_finder"],  # ttkbootstrap usa Pillow con Tk; PyInstaller no lo detecta
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, name="job-radar", console=False, upx=False)
