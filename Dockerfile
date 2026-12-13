# ---------- Etapa 1: dependencias ----------
# Se instalan las dependencias en una etapa aparte para que la imagen final sea liviana.
FROM python:3.12-slim AS dependencias
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---------- Etapa 2: imagen final ----------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000
WORKDIR /app

# Usuario sin privilegios: buena práctica de seguridad en contenedores.
RUN useradd --create-home --uid 10001 appuser
COPY --from=dependencias /install /usr/local
# El código queda a nombre del usuario sin privilegios: así puede leerlo sin importar
# los permisos que tengan los archivos en la máquina donde se construye la imagen.
COPY --chown=appuser:appuser app ./app
USER 10001

EXPOSE 8000
# Healthcheck de Docker (Kubernetes usa sus propias probes definidas en el chart).
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
