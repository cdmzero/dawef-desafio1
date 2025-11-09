#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/venv"
SERVER_HOST="127.0.0.1"
SERVER_PORT="9001"
SERVER_URL="http://${SERVER_HOST}:${SERVER_PORT}/admin"

if command -v python3 >/dev/null 2>&1; then
  BOOTSTRAP_PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
  BOOTSTRAP_PYTHON="python"
else
  echo "No se encontró un intérprete de Python (python3 ni python)" >&2
  exit 1
fi

cd "$PROJECT_ROOT"

if [ ! -d "$VENV_PATH" ]; then
  "$BOOTSTRAP_PYTHON" -m venv "$VENV_PATH"
fi

# shellcheck disable=SC1090
source "$VENV_PATH/bin/activate"

PYTHON_BIN="$VENV_PATH/bin/python"

if [ -f "$PROJECT_ROOT/requirements.txt" ]; then
  "$PYTHON_BIN" -m pip install --quiet --requirement "$PROJECT_ROOT/requirements.txt"
else
  "$PYTHON_BIN" -m pip install --quiet django==5.2.8
fi

"$PYTHON_BIN" "$PROJECT_ROOT/manage.py" migrate

"$PYTHON_BIN" "$PROJECT_ROOT/manage.py" runserver "${SERVER_HOST}:${SERVER_PORT}" &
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
