# logros-service

Trabajo K8S — Arquitectura de Software, Maestría en Ingeniería de Software, Universidad de La Sabana.

Microservicio en **FastAPI** que calcula el progreso de un usuario en un programa de logros por puntos (basado en el caso de Gamification). Se empaqueta con **Docker**, se despliega en **Kubernetes** con un chart de **Helm**, **ArgoCD** lo sincroniza desde este repositorio (GitOps) y un pipeline de **GitHub Actions** lo prueba, construye y publica en cada commit a `main`.

## Arquitectura del despliegue

```mermaid
flowchart LR
    Dev[Desarrollador] -->|git push a main| GH[(Repositorio GitHub)]
    GH -->|dispara| CI[GitHub Actions]
    CI -->|1. pytest| CI
    CI -->|2. docker build + push| GHCR[(GHCR: logros-service:sha-xxxxxxx)]
    CI -->|3. actualiza image.tag en values-dev.yaml| GH
    GH -->|ArgoCD observa el repositorio| ARGO[ArgoCD en Kubernetes]
    ARGO -->|helm template + sync automático| DEV[Namespace logros-dev]
    ARGO -.->|sync manual| PROD[Namespace logros-prod]
    DEV -->|descarga imagen| GHCR
```

| Herramienta | Papel en la solución |
|---|---|
| **Docker** | Imagen multi-etapa del microservicio, con usuario sin privilegios y healthcheck. |
| **Helm** | Chart `logros-service` con valores por defecto (`values.yaml`) y overrides por entorno (`values-dev.yaml`, `values-prod.yaml`). |
| **Kubernetes** | Ejecuta el Deployment, el Service, el ConfigMap y, en prod, el HorizontalPodAutoscaler. |
| **GitHub Actions** | CI/CD: pruebas, construcción y publicación de la imagen en GHCR, y actualización del tag en Git. |
| **ArgoCD** | CD con GitOps: mantiene el clúster igual a lo que dice el repositorio. Dev se sincroniza solo; prod, a mano. |

Más detalle en [docs/arquitectura.md](docs/arquitectura.md).

## Pipeline CI/CD

Archivo: `.github/workflows/ci-cd.yml`. Se ejecuta con cada commit en `main`.

1. **pruebas**: instala dependencias y corre `pytest`.
2. **construir-y-publicar**: construye la imagen y la publica en GHCR con el tag `sha-<commit>` y `latest`.
3. **actualizar-manifiestos**: escribe el nuevo tag en `helm/logros-service/values-dev.yaml` y hace commit. ArgoCD detecta ese cambio y despliega en dev.

Los cambios que solo tocan `values-*.yaml`, `docs/` o archivos `.md` no disparan el pipeline, para evitar un ciclo con el commit automático del tag.

## Entornos (overrides de Helm)

| Valor | Por defecto | Dev | Prod |
|---|---|---|---|
| `config.entorno` | default | dev | prod |
| `config.nivelLog` | info | debug | warning |
| Réplicas | 1 | 1 | HPA 2–5 (CPU 70 %) |
| Recursos (límite) | 200m / 128Mi | 200m / 128Mi | 500m / 256Mi |
| `image.tag` | appVersion | lo actualiza el pipeline | se promueve a mano |
| Sincronización en ArgoCD | — | automática (prune + selfHeal) | manual |

## Estructura

```
logros-service/
├── app/                      # Código del microservicio
│   ├── config.py             # Configuración desde variables de entorno (ConfigMap)
│   ├── dominio.py            # Reglas de negocio (sin dependencias externas)
│   └── main.py               # API HTTP (FastAPI)
├── tests/                    # Pruebas unitarias (dominio y API)
├── Dockerfile                # Imagen multi-etapa
├── helm/logros-service/      # Chart de Helm
│   ├── values.yaml           # Valores por defecto
│   ├── values-dev.yaml       # Overrides de DEV
│   ├── values-prod.yaml      # Overrides de PROD
│   └── templates/            # Deployment, Service, ConfigMap, HPA, Ingress
├── argocd/                   # Repositorio Git y aplicaciones de ArgoCD (dev y prod)
├── .github/workflows/        # Pipeline CI/CD
├── scripts/                  # Pruebas automáticas
└── docs/                     # Arquitectura
```

## API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/health` | Liveness probe |
| GET | `/ready` | Readiness probe |
| GET | `/api/v1/info` | Entorno, versión y mensaje (configuración aplicada por Helm) |
| GET | `/api/v1/logros` | Catálogo de logros |
| POST | `/api/v1/logros` | Agrega un logro (en memoria) |
| GET | `/api/v1/progreso?puntos=300` | Logros alcanzados, siguiente logro y porcentaje de avance |

## Pruebas

| Prueba | Comando |
|---|---|
| Unitarias (dominio y API) | `pytest -v` |
| Imagen Docker | `./scripts/probar-local.sh` |
| Chart de Helm (lint y diferencias dev/prod) | `./scripts/verificar-chart.sh` |
| Despliegue en el clúster | `./scripts/probar-cluster.sh dev` o `prod` |
