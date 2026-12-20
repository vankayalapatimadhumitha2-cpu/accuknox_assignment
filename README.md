# Accuknox – Django Trainee Assignment

A single Django project containing:

1. **Django Signals** – three experiments (`signals_demo` app) that prove the default behaviour of signals.
2. **Custom class** – a `Rectangle` class (`shapes` app).

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py test            # runs every proof (~6 s)
python manage.py runserver       # optional: see the evidence as JSON
```

| URL | What it shows |
|-----|---------------|
| `/signals/q1/` | sync vs async |
| `/signals/q2/` | thread comparison |
| `/signals/q3/` | transaction comparison |
| `/rectangle/?length=10&width=5` | Rectangle iteration |

## How it works

`signals_demo/signals.py` has one `post_save` receiver for `Order`. It records its thread id, whether it is inside a DB transaction, sleeps 2 s, and writes an `AuditLog` row. `signals_demo/proofs.py` runs the experiments and `signals_demo/tests.py` asserts the results.

### Q1 – Synchronous or asynchronous?  → **Synchronous**
The handler sleeps 2 s. If it were async, `save()` would return instantly and
`"save() returned"` would be logged before `"handler: finished"`.
Result: `save()` takes ≥ 2 s and the event order is
`calling save() → handler started → handler finished → save() returned`.
The caller is blocked until the handler finishes.

### Q2 – Same thread as the caller?  → **Yes**
`threading.get_ident()` is captured in the caller and inside the handler. They are equal.

### Q3 – Same database transaction?  → **Yes** (when the caller is inside a transaction)
The caller wraps `Order.objects.create()` in `transaction.atomic()` and then raises an exception to roll back.
- The handler sees `connection.in_atomic_block == True`.
- After rollback there are **0** `Order` rows *and* **0** `AuditLog` rows. The handler's write was rolled back with the caller's, so it shared the transaction.

(Tests use `TransactionTestCase` because plain `TestCase` wraps every test in a transaction, which would hide the behaviour.)

## Rectangle

```python
from shapes.rectangle import Rectangle
list(Rectangle(10, 5))   # [{'length': 10}, {'width': 5}]
for part in Rectangle(10, 5):
    print(part)          # {'length': 10}  then  {'width': 5}
```

`__iter__` is a generator that yields the length dict first, then the width dict. Non-int arguments raise `TypeError`.

## Structure

```
config/          project settings & urls
signals_demo/    models, signals.py, proofs.py, views, tests
shapes/          rectangle.py, views, tests
```
