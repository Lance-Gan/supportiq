# syntax=docker/dockerfile:1

FROM python:3.13-slim AS builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /build

RUN python -m venv /opt/venv

ENV PATH="/opt/venv/bin:${PATH}"

COPY backend/requirements.txt ./requirements.txt

RUN python -m pip install --upgrade pip \
    && python -m pip install \
        -r requirements.txt


FROM python:3.13-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/opt/venv/bin:${PATH}"

RUN groupadd \
        --gid 10001 \
        supportiq \
    && useradd \
        --uid 10001 \
        --gid supportiq \
        --create-home \
        --shell /usr/sbin/nologin \
        supportiq

WORKDIR /app

COPY --from=builder \
    /opt/venv \
    /opt/venv

COPY --chown=supportiq:supportiq \
    backend/app \
    ./app

COPY --chown=supportiq:supportiq \
    backend/migrations \
    ./migrations

COPY --chown=supportiq:supportiq \
    backend/scripts \
    ./scripts

COPY --chown=supportiq:supportiq \
    backend/alembic.ini \
    ./alembic.ini

COPY --chown=supportiq:supportiq \
    sample_data \
    /sample_data

USER supportiq

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s --start-period=20s --retries=5 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/database', timeout=3)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]