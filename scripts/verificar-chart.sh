#!/usr/bin/env bash
# Valida el chart y muestra cómo cambian los manifiestos según el entorno.
set -euo pipefail
CHART=helm/logros-service
helm lint "$CHART" -f "$CHART/values-dev.yaml"
helm lint "$CHART" -f "$CHART/values-prod.yaml"
echo "---- DEV ----";  helm template logros-service-dev  "$CHART" -f "$CHART/values-dev.yaml"  | grep -E "kind:|replicas:|APP_ENV|image:"
echo "---- PROD ----"; helm template logros-service-prod "$CHART" -f "$CHART/values-prod.yaml" | grep -E "kind:|replicas:|APP_ENV|image:|minReplicas"
