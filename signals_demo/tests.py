from django.test import TransactionTestCase

from . import proofs, signals


class SignalProofTests(TransactionTestCase):
    def test_q1_signals_are_synchronous(self):
        r = proofs.q1_sync_or_async()
        self.assertGreaterEqual(r["save_duration_seconds"], signals.HANDLER_SLEEP)
        self.assertEqual(
            r["event_order"],
            ["caller: calling save()", "handler: started",
             "handler: finished", "caller: save() returned"],
        )

    def test_q2_signals_run_in_same_thread(self):
        r = proofs.q2_same_thread()
        self.assertEqual(r["caller_thread_id"], r["handler_thread_id"])

    def test_q3_signals_run_in_same_transaction(self):
        r = proofs.q3_same_transaction()
        self.assertTrue(r["handler_saw_caller_atomic_block"])
        self.assertEqual(r["orders_after_rollback"], 0)
        self.assertEqual(r["audit_logs_after_rollback"], 0)
