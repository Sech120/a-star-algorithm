#!/usr/bin/env sh
# Arranca el planificador de rutas del Metro de Estocolmo.
# La primera vez crea el entorno virtual (.venv) e instala las dependencias.
set -e
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    echo "Creando el entorno virtual .venv ..."
    python3 -m venv .venv
fi

if ! .venv/bin/python -c "import importlib.util as u, sys; sys.exit(any(u.find_spec(m) is None for m in ('flask', 'networkx', 'weasyprint')))" >/dev/null 2>&1; then
    echo "Instalando las dependencias, solo la primera vez ..."
    .venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
fi

echo ""
echo "  Planificador en marcha: http://127.0.0.1:5000"
echo "  Para pararlo, pulsa Ctrl+C."
echo ""
exec .venv/bin/python app/app.py
