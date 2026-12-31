# LIL learner portal (my.legasinstitute.com). Build context: repository root.
FROM docker.io/library/python:3.13.18-slim-trixie AS build
WORKDIR /src
RUN pip install --no-cache-dir pyyaml==6.0.2
COPY tools/build_site.py tools/build_explainers.py tools/build_portal_courses.py tools/build_setup_missions.py tools/course_layout.py tools/build_moodle_bundle.py tools/export_moodle.py /src/tools/
COPY labkits/lil-check/lilcheck /src/labkits/lil-check/lilcheck
COPY labkits/tools.yaml /src/labkits/tools.yaml
COPY content /src/content
COPY moodle/theme/lil /src/moodle/theme/lil
RUN python3 tools/build_portal_courses.py --out /src/courses.json

FROM docker.io/library/python:3.13.18-slim-trixie
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORTAL_COURSES=/app/courses.json PORTAL_MEDIA=/data
RUN useradd --system --uid 10001 --home /app portal && mkdir -p /data && chown portal /data
WORKDIR /app
COPY portal/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY portal /app
COPY site/src/styles.css /app/students/static/portal/styles.css
COPY site/src/theme.js /app/students/static/portal/theme.js
COPY --from=build /src/courses.json /app/courses.json
RUN PORTAL_BUILD=1 python3 manage.py collectstatic --noinput -v 0 && rm -f /app/test.sqlite3 && chown -R portal /app/staticfiles
USER portal
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s CMD python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=4).status == 200 else 1)"
CMD ["sh", "-c", "python3 manage.py migrate --noinput && exec gunicorn lilportal.wsgi:application --bind 0.0.0.0:8000 --workers 2 --threads 4 --timeout 60 --forwarded-allow-ips='*' --access-logfile -"]
