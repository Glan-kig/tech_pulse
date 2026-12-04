import logging
from threading import Thread
from typing import Callable

from django.db import close_old_connections

logger = logging.getLogger(__name__)


def _run_email_task(task: Callable, args: tuple) -> None:
    close_old_connections()
    try:
        task(*args)
    except Exception:
        logger.exception("Échec de la tâche e-mail en arrière-plan")
    finally:
        close_old_connections()


def run_email_in_background(task: Callable, *args: object) -> None:
    thread = Thread(
        target=_run_email_task,
        args=(task, args),
        daemon=True,
        name="email-background",
    )
    thread.start()