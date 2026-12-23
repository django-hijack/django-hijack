import contextlib
import logging

from django.contrib.auth import user_logged_in
from django.contrib.auth.models import update_last_login
from django.dispatch import Signal, receiver

hijack_started = Signal()
hijack_ended = Signal()

logger = logging.getLogger("hijack")


@receiver(hijack_started)
def log_hijack_started(sender, hijacker, hijacked, **kwargs):
    """Log the start of a hijack."""
    logger.info("%s hijacked %s", hijacker, hijacked)


@receiver(hijack_ended)
def log_hijack_ended(sender, hijacker, hijacked, **kwargs):
    """Log the end of a hijack."""
    logger.info("%s released %s", hijacker, hijacked)


@contextlib.contextmanager
def no_update_last_login():
    """Disconnect any signals to ``update_last_login`` and reconnect them on exit."""
    kw = {"receiver": update_last_login}
    kw_id = {"receiver": update_last_login, "dispatch_uid": "update_last_login"}

    was_connected = user_logged_in.disconnect(**kw)
    was_connected_id = not was_connected and user_logged_in.disconnect(**kw_id)
    try:
        yield
    finally:
        # Restore signal if needed, even when the body raises
        if was_connected:
            user_logged_in.connect(**kw)
        elif was_connected_id:
            user_logged_in.connect(**kw_id)
