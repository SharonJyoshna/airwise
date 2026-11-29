"""Production entry point: gunicorn wsgi:app"""

from dotenv import load_dotenv

load_dotenv()  # reads .env for local development; no-op if the file is absent

from app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    app.run(port=app.config["PORT"])
