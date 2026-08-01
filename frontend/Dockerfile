# syntax=docker/dockerfile:1

FROM node:25-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./

RUN npm ci

COPY . .

ARG VITE_API_BASE_URL=/api

ENV VITE_API_BASE_URL="${VITE_API_BASE_URL}"

RUN npm run build


FROM nginxinc/nginx-unprivileged:stable-alpine AS runtime

COPY nginx.conf \
    /etc/nginx/conf.d/default.conf

COPY --from=builder \
    --chown=101:101 \
    /app/dist \
    /usr/share/nginx/html

EXPOSE 8080

HEALTHCHECK \
    --interval=10s \
    --timeout=5s \
    --start-period=10s \
    --retries=5 \
    CMD wget \
        -qO- \
        http://127.0.0.1:8080/healthz \
        > /dev/null \
        || exit 1