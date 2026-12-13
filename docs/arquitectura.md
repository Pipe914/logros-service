# Arquitectura del flujo de despliegue

```mermaid
flowchart LR
    Dev[Desarrollador] -->|git push a main| GH[(Repositorio GitHub)]
    GH -->|dispara| CI[GitHub Actions]
    CI -->|1. pytest| CI
    CI -->|2. docker build + push| GHCR[(GHCR: imagen logros-service:sha-xxxxxxx)]
    CI -->|3. actualiza image.tag en values-dev.yaml| GH
    GH -->|ArgoCD observa el repo| ARGO[ArgoCD en Kubernetes]
    ARGO -->|helm template + sync| K8S[Namespace logros-dev]
    K8S -->|descarga imagen| GHCR
    ARGO -.->|sync manual| PROD[Namespace logros-prod]
```

## Componentes

| Herramienta | Papel en la solución |
|---|---|
| **Docker** | Empaqueta el microservicio (FastAPI) en una imagen multi-etapa, con usuario sin privilegios y healthcheck. |
| **Helm** | Chart `logros-service` con valores por defecto (`values.yaml`) y overrides por entorno (`values-dev.yaml`, `values-prod.yaml`). |
| **Kubernetes** | Ejecuta el Deployment, Service, ConfigMap y, en prod, el HorizontalPodAutoscaler. |
| **GitHub Actions** (CI) | Prueba, construye y publica la imagen; luego actualiza el tag en Git. |
| **ArgoCD** (CD) | Lee el chart desde Git y mantiene el clúster igual al repositorio (GitOps). Dev se sincroniza solo; prod, a mano. |

## Diferencias por entorno (overrides de Helm)

| Valor | Por defecto | Dev | Prod |
|---|---|---|---|
| `config.entorno` | default | dev | prod |
| `config.nivelLog` | info | debug | warning |
| Réplicas | 1 | 1 | HPA 2–5 (CPU 70 %) |
| Recursos (límite) | 200m / 128Mi | 200m / 128Mi | 500m / 256Mi |
| `image.tag` | appVersion | lo actualiza el pipeline | se promueve a mano |
| Sincronización ArgoCD | — | automática (prune + selfHeal) | manual |
