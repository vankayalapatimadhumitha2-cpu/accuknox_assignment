"""
One post_save receiver that records facts about *where/when* it runs.
The proofs in proofs.py compare these facts with the caller's facts.
"""
import threading
import time

from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import AuditLog, Order

HANDLER_SLEEP = 2  # seconds; deliberately slow so sync/async is obvious
TRACE = {}         # filled by the handler on every call (demo only)


@receiver(post_save, sender=Order)
def order_saved(sender, instance, created, **kwargs):
    TRACE["events"].append("handler: started")
    TRACE["handler_thread_id"] = threading.get_ident()
    TRACE["handler_in_atomic_block"] = connection.in_atomic_block
    time.sleep(HANDLER_SLEEP)
    AuditLog.objects.create(message=f"order {instance.name} saved")
    TRACE["events"].append("handler: finished")


def reset_trace():
    TRACE.clear()
    TRACE["events"] = []
