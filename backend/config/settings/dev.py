from .base import *  # noqa

DEBUG = True
ALLOWED_HOSTS = ["*"]

# SQLite for quick local bring-up; will switch to Postgres in deployed envs.
DATABASES["default"] = {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": BASE_DIR / "db.sqlite3",
}
