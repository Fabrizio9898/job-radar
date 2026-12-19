"""Leer y guardar config.json, fuentes.json y .env sin perder lo que la interfaz no toca."""
import json
import os

from . import rutas


def leer_json(ruta, defecto=None):
    if not ruta.exists():
        return defecto
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar_json(ruta, datos):
    """Escritura atómica: si se corta a la mitad, el archivo anterior queda intacto."""
    temporal = ruta.with_name(ruta.name + ".tmp")
    temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporal.replace(ruta)


def leer_config(ruta=None):
    """config.json, o config.example.json si todavía no existe."""
    ruta = ruta or rutas.CONFIG
    if not ruta.exists():
        ruta = rutas.CONFIG_EJEMPLO
    return leer_json(ruta, {})


def guardar_config(cambios, ruta=None):
    """Pisa solo las claves que vienen en `cambios`; las secciones (dicts) se combinan clave por clave.

    Así se conservan las claves que la interfaz no conoce y el orden del archivo."""
    ruta = ruta or rutas.CONFIG
    config = leer_config(ruta)
    for clave, valor in cambios.items():
        if isinstance(valor, dict) and isinstance(config.get(clave), dict):
            config[clave].update(valor)
        else:
            config[clave] = valor
    guardar_json(ruta, config)
    return config


def leer_env(ruta=None):
    ruta = ruta or rutas.ENV
    valores = {}
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                valores[clave.strip()] = valor.strip()
    return valores


def guardar_env(valores, ruta=None, ejemplo=None):
    """Reemplaza CLAVE=valor en su línea y agrega las que falten. Comentarios y otras líneas quedan igual."""
    ruta = ruta or rutas.ENV
    ejemplo = ejemplo or rutas.ENV_EJEMPLO
    base = ruta if ruta.exists() else ejemplo
    lineas = base.read_text(encoding="utf-8").splitlines() if base.exists() else []
    pendientes = dict(valores)
    for i, linea in enumerate(lineas):
        limpia = linea.strip()
        if limpia.startswith("#") or "=" not in limpia:
            continue
        clave = limpia.split("=", 1)[0].strip()
        if clave in pendientes:
            lineas[i] = f"{clave}={pendientes.pop(clave)}"
    lineas += [f"{clave}={valor}" for clave, valor in pendientes.items()]
    temporal = ruta.with_name(ruta.name + ".tmp")
    temporal.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    temporal.replace(ruta)
    try:
        os.chmod(ruta, 0o600)  # tiene la clave de Gmail
    except OSError:
        pass
