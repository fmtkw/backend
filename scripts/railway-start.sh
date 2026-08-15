#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "Running migrations…"
python manage.py migrate --noinput

echo "Collecting static files…"
python manage.py collectstatic --noinput

echo "Starting Gunicorn on port ${PORT:-8000}…"
# Bind dual-stack: Railway's healthcheck prober may reach the container over IPv6.
exec gunicorn config.wsgi:application \
  --bind "[::]:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  --log-level info
