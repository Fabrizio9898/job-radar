"""Dónde está cada archivo del proyecto."""
from config import RAIZ

CONFIG = RAIZ / "config.json"
CONFIG_EJEMPLO = RAIZ / "config.example.json"
FUENTES = RAIZ / "fuentes.json"
CATALOGO = RAIZ / "catalogo_fuentes.json"
ENV = RAIZ / ".env"
ENV_EJEMPLO = RAIZ / ".env.example"
OFERTAS = RAIZ / "ofertas.csv"
POSTULACIONES = RAIZ / "postulaciones"
HISTORIAL = POSTULACIONES / "historial-diario.log"
