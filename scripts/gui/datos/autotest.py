#!/usr/bin/env python3
"""Autocomprobación de la lógica de la interfaz (sin pantalla): python scripts/gui/datos/autotest.py"""
import json
import pathlib
import re
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from gui.datos import archivos, catalogo, ejecucion, regex, resultados, rutas  # noqa: E402


def probar_regex():
    assert regex.partir("a|b(c|d)|[x|y]|\\||e") == ["a", "b(c|d)", "[x|y]", "\\|", "e"]
    assert regex.partir("") == []
    config = archivos.leer_config()
    textos = [v for v in config.get("filtros", {}).values() if isinstance(v, str)]
    textos += [config.get("ajuste", {}).get("stack", "")]
    for texto in filter(None, textos):
        assert regex.unir(regex.partir(texto)) == texto, texto  # ida y vuelta exacta
    assert regex.error_de("(abc") == "tiene un paréntesis \"(\" sin cerrar"
    assert regex.error_de("abc|d") is None
    assert regex.termino_seguro("c++") == re.escape("c++") and regex.termino_seguro(".net") == ".net"


def probar_archivos(tmp):
    ruta = tmp / "config.json"
    archivos.guardar_json(ruta, {"perfil": {"nombre": "A", "extra": 1}, "otra": [1], "pais": "X"})
    archivos.guardar_config({"perfil": {"nombre": "B"}, "pais": "Y"}, ruta)
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    assert datos == {"perfil": {"nombre": "B", "extra": 1}, "otra": [1], "pais": "Y"}, datos
    assert list(datos) == ["perfil", "otra", "pais"]

    ejemplo = tmp / ".env.example"
    ejemplo.write_text("# comentario\nEMAIL_USER=\nEMAIL_APP_PASSWORD=\n", encoding="utf-8")
    env = tmp / ".env"
    archivos.guardar_env({"EMAIL_USER": "a@b.com"}, env, ejemplo)
    archivos.guardar_env({"EMAIL_APP_PASSWORD": "x y", "OTRA": "1"}, env, ejemplo)
    assert env.read_text(encoding="utf-8") == "# comentario\nEMAIL_USER=a@b.com\nEMAIL_APP_PASSWORD=x y\nOTRA=1\n"
    assert archivos.leer_env(env)["EMAIL_USER"] == "a@b.com"


def probar_resultados(tmp):
    import ofertas
    base = {c: "" for c in ofertas.CAMPOS}
    filas = [
        {**base, "fecha": "2026-12-10", "url": "https://a.com/1", "empresa": "A", "puesto": "P1", "estado": "nueva", "ajuste": "bajo"},
        {**base, "fecha": "2026-12-10", "url": "https://a.com/2", "empresa": "B", "puesto": "P2", "estado": "nueva", "ajuste": "alto",
         "contacto": "rh@b.com"},
        {**base, "fecha": "2026-12-09", "url": "https://a.com/3", "empresa": "C", "puesto": "P3", "estado": "aplicada",
         "contacto": "rh@c.com", "postulada_el": "2026-12-10"},
        {**base, "fecha": "2026-12-09", "url": "https://a.com/4", "empresa": "D", "puesto": "P4", "estado": "descartada"},
    ]
    (tmp / "diario-2026-12-08.md").write_text("# x", encoding="utf-8")
    assert resultados.dias(filas, tmp) == ["2026-12-10", "2026-12-09", "2026-12-08"]
    d = resultados.del_dia(filas, "2026-12-10")
    assert [f["empresa"] for f in d["enviados"]] == ["C"]
    assert [f["empresa"] for f in d["con_mail"]] == ["B"] and [f["empresa"] for f in d["sin_mail"]] == ["A"]
    assert d["postuladas"] == [] and d["registradas"] == 2 and d["alto"] == 1 and d["pendientes"] == 2
    # Una búsqueda anterior muestra todo lo que encontró, también lo postulado y lo descartado.
    viejo = resultados.del_dia(filas, "2026-12-09")
    assert [f["empresa"] for f in viejo["con_mail"]] == ["C"] and [f["empresa"] for f in viejo["sin_mail"]] == ["D"]
    assert viejo["pendientes"] == 0
    assert resultados.fecha_legible("2026-12-14") == "Lunes 14 de diciembre de 2026"

    (tmp / "2026-12-10").mkdir()
    (tmp / "2026-12-10" / "textos.json").write_text(json.dumps({"https://a.com/1": "Descripción larga"}), encoding="utf-8")
    assert resultados.texto_oferta(filas[0], tmp) == "Descripción larga"
    assert resultados.texto_oferta(filas[1], tmp) == ""  # sin texto: no se muestra "Ver oferta"

    csv = tmp / "ofertas.csv"
    ofertas.escribir(csv, filas)
    assert resultados.marcar_postulada("https://a.com/1?utm_source=x", csv)
    assert ofertas.leer(csv)[0]["estado"] == "aplicada"


def probar_catalogo():
    cat = catalogo.leer_catalogo()
    assert cat, "falta catalogo_fuentes.json"
    for nombre, rubro in cat.items():
        assert set(rubro) <= set(catalogo.TIPOS) | {"descripcion", "puestos_sugeridos"}, nombre
        for p in rubro.get("puestos_sugeridos", []):
            assert regex.error_de(p) is None, p
    f = {"greenhouse": ["a"]}
    catalogo.activar(f, "greenhouse", "b")
    catalogo.activar(f, "lever", "c")
    catalogo.activar(f, "greenhouse", "a", False)
    assert f == {"greenhouse": ["b"], "lever": ["c"]}
    assert catalogo.agregar_puestos("dev|engineer", ["engineer", "nurse"]) == "dev|engineer|nurse"


def probar_ejecucion():
    cmd = ejecucion.comando(enviar=True, maximo=3, palabras="java, spring", dias=7)
    assert cmd[3:] == ["--enviar", "--max", "3", "--palabras", "java, spring", "--dias", "7"], cmd
    assert pathlib.Path(cmd[2]) == rutas.RAIZ / "scripts" / "diario.py"


def main():
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        probar_regex()
        probar_archivos(tmp)
        probar_resultados(tmp)
        probar_catalogo()
        probar_ejecucion()
    print("gui: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
