import logging

from django.dispatch import receiver

from hijack import signals

logger = logging.getLogger("hijack")


@receiver(signals.hijack_started)
def log_hijack_started(sender, hijacker, hijacked, **kwargs):
    """Log the start of a hijack."""
    logger.info("%s hijacked %s", hijacker, hijacked)


@receiver(signals.hijack_ended)
def log_hijack_ended(sender, hijacker, hijacked, **kwargs):
    """Log the end of a hijack."""
    logger.info("%s released %s", hijacker, hijacked)
