from django.db import models


class Order(models.Model):
    """The model whose save() fires the post_save signal we are inspecting."""
    name = models.CharField(max_length=50)


class AuditLog(models.Model):
    """Row written *by the signal handler*. Used to prove transaction behaviour."""
    message = models.CharField(max_length=100)
