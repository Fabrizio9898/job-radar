#!/usr/bin/env bash
# Equivalente Linux/macOS de run-diario.bat: corre el ciclo diario y deja el log.
cd "$(dirname "$0")" || exit 1
mkdir -p postulaciones
echo "=== $(date '+%F %T') ===" >> postulaciones/historial-diario.log
exec .venv/bin/python scripts/diario.py "$@" >> postulaciones/historial-diario.log 2>&1
