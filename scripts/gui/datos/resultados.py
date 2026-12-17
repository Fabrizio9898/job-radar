"""Resultados por día a partir de ofertas.csv y postulaciones/."""
import datetime as dt
import json
import re

import ofertas

from . import rutas

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
ORDEN_AJUSTE = {"alto": 0, "medio": 1, "bajo": 2}
FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def leer_ofertas(ruta=None):
    return ofertas.leer(ruta or rutas.OFERTAS)


def fecha_legible(dia):
    try:
        d = dt.date.fromisoformat(dia)
    except ValueError:
        return dia
    return f"{DIAS_SEMANA[d.weekday()]} {d.day} de {MESES[d.month - 1]} de {d.year}"


def tiene_mail(fila):
    return "@" in (fila.get("contacto") or "")


def dias(filas, postulaciones=None):
    """Días con actividad: ofertas registradas, postulaciones o reportes diarios. Más reciente primero."""
    postulaciones = postulaciones or rutas.POSTULACIONES
    vistos = {f.get("fecha", "") for f in filas} | {f.get("postulada_el", "") for f in filas}
    if postulaciones.exists():
        vistos |= {p.stem.removeprefix("diario-") for p in postulaciones.glob("diario-*.md")}
    return sorted((d for d in vistos if FECHA.match(d or "")), reverse=True)


def _ordenar(lista):
    return sorted(lista, key=lambda f: (ORDEN_AJUSTE.get(f.get("ajuste", ""), 3), f.get("empresa", "").lower()))


def del_dia(filas, dia):
    """Separa lo de un día en: mails enviados y postuladas por link ese día, y todas las ofertas que encontró
    la búsqueda de ese día (con y sin mail), estén postuladas o no."""
    postuladas = [f for f in filas if f.get("postulada_el") == dia]
    encontradas = [f for f in filas if f.get("fecha") == dia]
    return {
        "enviados": _ordenar(f for f in postuladas if tiene_mail(f)),
        "postuladas": _ordenar(f for f in postuladas if not tiene_mail(f)),
        "con_mail": _ordenar(f for f in encontradas if tiene_mail(f)),
        "sin_mail": _ordenar(f for f in encontradas if not tiene_mail(f)),
        "registradas": len(encontradas),
        "pendientes": sum(f.get("estado") == "nueva" for f in encontradas),
        "alto": sum(f.get("ajuste") == "alto" for f in encontradas),
    }


def resumen_general(filas):
    cola = [f for f in filas if f.get("estado") == "nueva"]
    return {"cola": len(cola), "alto": sum(f.get("ajuste") == "alto" for f in cola),
            "aplicadas": sum(f.get("estado") == "aplicada" for f in filas), "total": len(filas)}


_textos = {}


def texto_oferta(fila, postulaciones=None):
    """Descripción guardada de la oferta (textos.json del día, si no el extracto del CSV). '' si no hay."""
    postulaciones = postulaciones or rutas.POSTULACIONES
    archivo = postulaciones / fila.get("fecha", "") / "textos.json"
    clave = str(archivo)
    if clave not in _textos:
        try:
            _textos[clave] = json.loads(archivo.read_text(encoding="utf-8")) if archivo.is_file() else {}
        except ValueError:
            _textos[clave] = {}
    return (_textos[clave].get(fila.get("url", "")) or fila.get("notas") or "").strip()


def olvidar_textos():
    _textos.clear()


def borrador(fila):
    """Ruta del .eml que dejó diario.py ('Borrador listo: postulaciones/...'), si existe."""
    paso = fila.get("proximo_paso") or ""
    if not paso.startswith("Borrador listo:"):
        return None
    ruta = rutas.RAIZ / paso.split(":", 1)[1].strip()
    return ruta if ruta.is_file() else None


def marcar_postulada(url, ruta=None):
    """Marca la oferta como aplicada hoy (lo mismo que ofertas.py set URL estado=aplicada)."""
    ruta = ruta or rutas.OFERTAS
    filas = ofertas.leer(ruta)
    fila, _ = ofertas.buscar_duplicado(filas, url)
    if not fila:
        return False
    hoy = dt.date.today().isoformat()
    fila.update(estado="aplicada", postulada_el=hoy, ultima_actualizacion=hoy,
                proximo_paso="Seguimiento a los 5-7 días hábiles")
    ofertas.escribir(ruta, filas)
    return True


def ultima_corrida(historial=None):
    historial = historial or rutas.HISTORIAL
    if not historial.exists():
        return ""
    marcas = re.findall(r"^=== (.+?) ===", historial.read_text(encoding="utf-8", errors="replace"), re.M)
    return marcas[-1] if marcas else ""
