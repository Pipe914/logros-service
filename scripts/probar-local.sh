#!/usr/bin/env bash
# Construye la imagen Docker y la prueba localmente (sin Kubernetes).
set -euo pipefail
docker build -t logros-service:local .
docker rm -f logros-local >/dev/null 2>&1 || true
docker run -d --name logros-local -p 8000:8000 -e APP_ENV=docker-local logros-service:local
sleep 3
curl -s http://localhost:8000/health; echo
curl -s http://localhost:8000/api/v1/info; echo
curl -s "http://localhost:8000/api/v1/progreso?puntos=300"; echo
echo "Para detenerlo: docker rm -f logros-local"
