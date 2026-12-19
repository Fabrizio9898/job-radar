#!/usr/bin/env bash
# Abre la interfaz gráfica de job-radar.
cd "$(dirname "$0")" || exit 1
exec .venv/bin/python scripts/gui "$@"
