import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mycrm.settings")

if __name__ == "__main__":
    import django

    django.setup()

    # Build static assets before the production WSGI server starts.
    from django.core.management import call_command

    call_command("collectstatic", "--noinput")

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
