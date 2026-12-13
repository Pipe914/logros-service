#!/usr/bin/env bash
# Prueba de humo del microservicio desplegado por ArgoCD en Kubernetes.
# Por defecto usa el dominio interno del Service (*.svc.cluster.local).
# Si el servicio se expone con IP pública, se puede indicar la URL:
#   URL=http://<ip-publica> ./scripts/probar-cluster.sh prod
# Uso: ./scripts/probar-cluster.sh dev      (o prod)
set -euo pipefail

ENTORNO="${1:-dev}"
NS="logros-${ENTORNO}"
SVC="logros-service-${ENTORNO}"
URL="${URL:-http://${SVC}.${NS}.svc.cluster.local}"

echo "== Despliegue en el namespace ${NS}"
kubectl -n "$NS" rollout status "deploy/${SVC}" --timeout=120s
kubectl -n "$NS" get pods

echo
echo "== Endpoints (${URL})"
for ruta in /health /ready /api/v1/info "/api/v1/progreso?puntos=300"; do
  printf '%-30s ' "$ruta"
  curl -fsS "${URL}${ruta}"
  echo
done

echo
# El entorno que responde el servicio viene del ConfigMap que genera Helm con los overrides.
if curl -fsS "${URL}/api/v1/info" | grep -q "\"entorno\":\"${ENTORNO}\""; then
  echo "OK: el servicio responde con la configuración del entorno ${ENTORNO}"
else
  echo "ERROR: el servicio no responde con la configuración del entorno ${ENTORNO}" >&2
  exit 1
fi

if [ "$ENTORNO" = "prod" ]; then
  echo
  echo "== Autoescalado (HPA)"
  kubectl -n "$NS" get hpa
fi
