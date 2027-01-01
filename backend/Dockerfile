FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

RUN useradd --create-home --shell /bin/bash appuser

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV UV_PYTHON_INSTALL_DIR=/opt/uv/python

# Instala dependências primeiro para aproveitar cache de layers
COPY pyproject.toml uv.lock* /app/
RUN uv sync --frozen --no-dev --no-install-project

# Copia código-fonte e finaliza instalação sem deps de dev
COPY . /app/
RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH"

# Coleta arquivos estáticos no build (sem escrita em runtime)
RUN SECRET_KEY=build-collectstatic-only DATABASE_URL=sqlite:///:memory: python manage.py collectstatic --noinput \
    && chown -R appuser:appuser /app \
    && chmod -R a+rX /opt/uv

USER appuser

# Process-only liveness probe; does not check external dependencies.
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/livez', timeout=2)" || exit 1

CMD ["sh", "-c", "exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 8 --timeout 60 --access-logfile - --error-logfile -"]
