#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/venv"
SERVER_HOST="127.0.0.1"
SERVER_PORT="9001"
SERVER_URL="http://${SERVER_HOST}:${SERVER_PORT}/admin"

cd "$PROJECT_ROOT"

if [ ! -d "$VENV_PATH" ]; then
  python3 -m venv "$VENV_PATH"
fi

# shellcheck disable=SC1090
source "$VENV_PATH/bin/activate"

if [ -f "$PROJECT_ROOT/requirements.txt" ]; then
  pip install --quiet --requirement "$PROJECT_ROOT/requirements.txt"
else
  pip install --quiet django==5.2.8
fi

python "$PROJECT_ROOT/manage.py" migrate

python "$PROJECT_ROOT/manage.py" runserver "${SERVER_HOST}:${SERVER_PORT}" &
SERVER_PID=$!

cleanup() {
  if ps -p "$SERVER_PID" >/dev/null 2>&1; then
    kill "$SERVER_PID"
  fi
}
trap cleanup EXIT

# Esperar a que el servidor esté arriba (máximo 10 intentos)
for i in {1..10}; do
  if curl --silent --head --fail "http://${SERVER_HOST}:${SERVER_PORT}" >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

if command -v open >/dev/null 2>&1; then
  open "$SERVER_URL"
else
  python -m webbrowser "$SERVER_URL"
fi

echo "Servidor disponible en ${SERVER_URL}"
echo "Credenciales de acceso:"
echo "  Usuario: admin"
echo "  Contraseña: admin123"

wait "$SERVER_PID"
