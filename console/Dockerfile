# LIL Console (console.legasinstitute.com, private — lil-ops only). Build context: repository root.
FROM docker.io/library/python:3.13.18-slim-trixie
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --system --uid 10002 --home /app console
WORKDIR /app
COPY console/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY console /app
COPY content/paths.yaml /app/catalogue.yaml
RUN CONSOLE_BUILD=1 python3 manage.py collectstatic --noinput -v 0 && rm -f /app/test.sqlite3 && chown -R console /app/staticfiles
USER console
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s CMD python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=4).status == 200 else 1)"
CMD ["sh", "-c", "python3 manage.py migrate --noinput && python3 manage.py seed_roles && exec gunicorn lilconsole.wsgi:application --bind 0.0.0.0:8000 --workers 2 --threads 4 --timeout 60 --forwarded-allow-ips='*' --access-logfile -"]
