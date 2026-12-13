#!/usr/bin/env bash
# Corre la búsqueda diaria y deja el log en postulaciones/historial-diario.log.
# Equivalente a run-diario.bat para Debian/Ubuntu.
cd "$(dirname "$0")"
mkdir -p postulaciones
echo "=== $(date) ===" >> "postulaciones/historial-diario.log"
./.venv/bin/python scripts/diario.py "$@" >> "postulaciones/historial-diario.log" 2>&1
