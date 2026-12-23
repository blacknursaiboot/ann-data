#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # Clear all sessions on server start (dev only)
    if len(sys.argv) > 1 and sys.argv[1] == 'runserver':
        try:
            import django
            django.setup()
            from django.contrib.sessions.models import Session
            Session.objects.all().delete()
            print("All sessions cleared — everyone must sign in again.")
        except Exception as e:
            print("Session clear skipped:", e)

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()