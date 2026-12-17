#!/usr/bin/env bash
# Instala job-radar y programa la búsqueda diaria en Linux (timer de systemd del usuario, sin sudo).
# Uso:  ./instalar.sh [--hora 09:00] [--sin-tarea]
set -euo pipefail
cd "$(dirname "$0")"
RAIZ="$(pwd)"
HORA="09:00"
SIN_TAREA=0
while [ $# -gt 0 ]; do
    case "$1" in
        --hora) HORA="$2"; shift 2 ;;
        --sin-tarea) SIN_TAREA=1; shift ;;
        *) echo "Opción desconocida: $1"; exit 1 ;;
    esac
done
if ! [[ "$HORA" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]]; then
    echo "Hora inválida: $HORA (formato HH:MM)"; exit 1
fi

echo "1/4  Entorno virtual de Python (.venv)"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt

echo "2/4  Configuración"
if [ ! -f config.json ]; then
    cp config.example.json config.json
    echo "     Se creó config.json: completalo con tus datos, stack y filtros."
fi

echo "3/4  Autocomprobación"
.venv/bin/python scripts/diario.py --test
.venv/bin/python scripts/agente.py --test
chmod +x run-diario.sh run-gui.sh
.venv/bin/python -c "import tkinter" 2>/dev/null || echo "     Aviso: para la interfaz gráfica falta Tk (Fedora: sudo dnf install python3-tkinter · Debian/Ubuntu: sudo apt install python3-tk)"

if [ "$SIN_TAREA" = 1 ]; then echo "4/4  Tarea programada: omitida (--sin-tarea)"; exit 0; fi

echo "4/4  Timer 'jobradar-diario' todos los días a las $HORA"
UNIDADES="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
mkdir -p "$UNIDADES"
cat > "$UNIDADES/jobradar-diario.service" <<EOF
[Unit]
Description=job-radar: búsqueda laboral diaria
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
WorkingDirectory=$RAIZ
ExecStart=$RAIZ/run-diario.sh
TimeoutStartSec=1h
EOF
# Persistent: si la PC estaba apagada a esa hora, corre apenas se prende.
cat > "$UNIDADES/jobradar-diario.timer" <<EOF
[Unit]
Description=job-radar todos los días a las $HORA

[Timer]
OnCalendar=*-*-* $HORA:00
Persistent=true

[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now jobradar-diario.timer

echo ""
echo "Listo. Probalo ya mismo con:  ./run-diario.sh"
echo "Próxima corrida:              systemctl --user list-timers jobradar-diario.timer"
echo "Desinstalar la tarea:         systemctl --user disable --now jobradar-diario.timer"
echo "El reporte queda en postulaciones/diario-FECHA.md y el log en postulaciones/historial-diario.log"
