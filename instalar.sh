#!/usr/bin/env bash
# Instala job-radar y programa la búsqueda diaria en Debian/Ubuntu (via cron).
# Uso:  ./instalar.sh [HH:MM] [--sin-tarea]
#       ./instalar.sh 07:30            -> corre todos los días a las 07:30
#       ./instalar.sh --sin-tarea       -> instala sin programar la tarea
set -euo pipefail
cd "$(dirname "$0")"

HORA="09:00"
SIN_TAREA=0
for arg in "$@"; do
    case "$arg" in
        --sin-tarea|-s) SIN_TAREA=1 ;;
        [0-9][0-9]:[0-9][0-9]) HORA="$arg" ;;
        *) echo "Opción no reconocida: $arg" >&2; exit 1 ;;
    esac
done

echo "1/4  Entorno virtual de Python (.venv)"
if ! command -v python3 >/dev/null 2>&1; then
    echo "     Falta Python 3. Instalalo con:" >&2
    echo "       sudo apt update && sudo apt install -y python3 python3-venv" >&2
    exit 1
fi
# venv requiere el paquete python3-venv en Debian/Ubuntu.
if ! python3 -m venv --help >/dev/null 2>&1; then
    echo "     Falta el módulo venv. Instalalo con:" >&2
    echo "       sudo apt update && sudo apt install -y python3-venv" >&2
    exit 1
fi
[ -d ".venv" ] || python3 -m venv .venv
./.venv/bin/python -m pip install --quiet --upgrade pip
./.venv/bin/python -m pip install --quiet -r requirements.txt

echo "2/4  Configuración"
if [ ! -f config.json ]; then
    cp config.example.json config.json
    echo "     Se creó config.json: completalo con tus datos, stack y filtros."
fi

echo "3/4  Autocomprobación"
./.venv/bin/python scripts/diario.py --test
./.venv/bin/python scripts/agente.py --test

if [ "$SIN_TAREA" -eq 1 ]; then
    echo "4/4  Tarea programada: omitida (--sin-tarea)"
    exit 0
fi

echo "4/4  Cron: todos los días a las $HORA"
MIN="${HORA#*:}"
HRS="${HORA%:*}"
RUTA="$(pwd)/run-diario.sh"
LINEA_CRON="$MIN $HRS * * * $RUTA"
# Reemplaza cualquier entrada anterior de run-diario.sh y agrega la nueva.
( crontab -l 2>/dev/null | grep -vF "run-diario.sh" ; echo "$LINEA_CRON" ) | crontab -

echo ""
echo "Listo. Probalo ya mismo con:  ./run-diario.sh"
echo "El reporte queda en postulaciones/diario-FECHA.md y el log en postulaciones/historial-diario.log"
echo "Para ver la tarea programada: crontab -l   |   Para quitarla: crontab -e"
