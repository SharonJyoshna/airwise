FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY wsgi.py .
COPY app app
COPY static static
RUN useradd -m appuser
USER appuser
ENV PORT=8080
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import os,urllib.request as u; u.urlopen(f'http://localhost:{os.environ[\"PORT\"]}/healthz')"
CMD exec gunicorn --bind :$PORT --workers 2 wsgi:app
