"""Each function runs an experiment and returns evidence as a dict."""
import threading
import time

from django.db import connection, transaction

from . import signals
from .models import AuditLog, Order


def q1_sync_or_async():
    """
    If the signal were async, save() would return immediately and
    'save() returned' would be logged BEFORE 'handler: finished'.
    """
    signals.reset_trace()
    events = signals.TRACE["events"]
    events.append("caller: calling save()")
    t0 = time.monotonic()
    Order.objects.create(name="q1")
    elapsed = time.monotonic() - t0
    events.append("caller: save() returned")
    return {
        "event_order": list(events),
        "save_duration_seconds": round(elapsed, 2),
        "handler_sleep_seconds": signals.HANDLER_SLEEP,
        "conclusion": "SYNCHRONOUS" if elapsed >= signals.HANDLER_SLEEP else "ASYNCHRONOUS",
    }


def q2_same_thread():
    signals.reset_trace()
    caller_thread = threading.get_ident()
    Order.objects.create(name="q2")
    handler_thread = signals.TRACE["handler_thread_id"]
    return {
        "caller_thread_id": caller_thread,
        "handler_thread_id": handler_thread,
        "conclusion": "SAME THREAD" if caller_thread == handler_thread else "DIFFERENT THREAD",
    }


class _ForceRollback(Exception):
    pass


def q3_same_transaction():
    """
    The caller opens a transaction, saves an Order (handler writes an AuditLog),
    then rolls back. If the handler used a separate transaction, its AuditLog
    row would survive. It does not -> same transaction.
    """
    Order.objects.all().delete()
    AuditLog.objects.all().delete()
    signals.reset_trace()
    try:
        with transaction.atomic():
            Order.objects.create(name="q3")
            inside = signals.TRACE["handler_in_atomic_block"]
            raise _ForceRollback()
    except _ForceRollback:
        pass
    orders, logs = Order.objects.count(), AuditLog.objects.count()
    return {
        "handler_saw_caller_atomic_block": inside,
        "orders_after_rollback": orders,
        "audit_logs_after_rollback": logs,
        "conclusion": "SAME TRANSACTION" if (orders == 0 and logs == 0)
                      else "SEPARATE TRANSACTION",
    }
