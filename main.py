import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mycrm.settings")

if __name__ == "__main__":
    from gunicorn.app.wsgiapp import run

    sys.argv = [
        "gunicorn",
        "mycrm.wsgi:application",
        "--bind",
        "0.0.0.0:8080",
        "--workers",
        os.getenv("WEB_CONCURRENCY", "2"),
        "--access-logfile",
        "-",
        "--error-logfile",
        "-",
    ]
    run()
