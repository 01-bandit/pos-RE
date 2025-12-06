#!/usr/bin/env python
"""Lightweight Django entrypoint scaffold; run after installing Django.
This will use config.settings.dev by default."""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django is not installed. Install it in your environment to run the project."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
