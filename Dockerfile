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
CMD exec gunicorn --bind :$PORT --workers 2 wsgi:app
