# Shared image for the two FastAPI services (Agent BlackBox + ProcurementOps).
# The Cloud Run service sets the container command:
#   agent-blackbox:  uvicorn backend.app.api.main:app --host 0.0.0.0 --port $PORT
#   procurementops:  uvicorn business_systems.procurementops.backend.app.main:app --host 0.0.0.0 --port $PORT
FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY business_systems ./business_systems
COPY shared ./shared
COPY scripts ./scripts

ENV PYTHONUNBUFFERED=1

# Default command runs Agent BlackBox; the ProcurementOps service overrides args.
CMD exec uvicorn backend.app.api.main:app --host 0.0.0.0 --port ${PORT:-8000}
