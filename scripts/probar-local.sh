#!/usr/bin/env bash
# Construye la imagen Docker y prueba el contenedor localmente (sin Kubernetes).
set -euo pipefail

docker build -t logros-service:local .
docker rm -f logros-local >/dev/null 2>&1 || true
docker run -d --name logros-local -p 8000:8000 -e APP_ENV=docker-local logros-service:local >/dev/null

# Espera a que el servicio responda (máximo 30 segundos).
for _ in $(seq 1 30); do
  if curl -fs http://localhost:8000/health >/dev/null; then break; fi
  sleep 1
done
if ! curl -fs http://localhost:8000/health >/dev/null; then
  echo "ERROR: el contenedor no respondió. Logs:" >&2
  docker logs logros-local >&2
  exit 1
fi

echo
for ruta in /health /api/v1/info "/api/v1/progreso?puntos=300"; do
  printf '%-28s ' "$ruta"
  curl -fsS "http://localhost:8000${ruta}"
  echo
done
echo
echo "OK: el contenedor responde. Para detenerlo: docker rm -f logros-local"
