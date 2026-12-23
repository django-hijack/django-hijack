from enum import StrEnum

from django.contrib.admin.models import CHANGE, LogEntry
from django.dispatch import receiver

from hijack import signals


class HijackLogEntry(StrEnum):
    STARTED = "Hijacked user."
    ENDED = "Released hijacked user."


@receiver(signals.hijack_started)
def log_hijack_started(sender, hijacker, hijacked, **kwargs):
    """Log the start of a hijack."""
    LogEntry.objects.log_actions(
        user_id=hijacker.pk,
        queryset=[hijacked],
        action_flag=CHANGE,
        change_message=HijackLogEntry.STARTED,
        single_object=True,
    )


@receiver(signals.hijack_ended)
def log_hijack_ended(sender, hijacker, hijacked, **kwargs):
    """Log the end of a hijack."""
    LogEntry.objects.log_actions(
        user_id=hijacker.pk,
        queryset=[hijacked],
        action_flag=CHANGE,
        change_message=HijackLogEntry.ENDED,
        single_object=True,
    )
