# ABOUTME: Container image for the Python backend, built from the project root.
# ABOUTME: Installs only the backend's locked dependencies and listens on PORT (default 8000).

FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# Dependencies are a separate layer, so code changes don't reinstall them
COPY pyproject.toml uv.lock ./
COPY services/backend/pyproject.toml services/backend/
RUN uv sync --frozen --no-dev --package backend --no-install-workspace

COPY services/backend services/backend
RUN uv sync --frozen --no-dev --package backend --no-editable

FROM python:3.12-slim
COPY --from=build /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PORT=8000
USER nobody
# 0.0.0.0 accepts connections from outside the container
CMD ["sh", "-c", "exec uvicorn backend.main:app --host 0.0.0.0 --port $PORT"]
