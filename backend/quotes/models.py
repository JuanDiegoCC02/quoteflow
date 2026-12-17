from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Service(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(max_length=1000)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    base_days = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class QuoteRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        ESTIMATED = "estimated"
        ACCEPTED = "accepted"

    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quotes")
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    title = models.CharField(max_length=150)
    description = models.TextField(max_length=3000)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Estimate(models.Model):
    quote = models.OneToOneField(QuoteRequest, on_delete=models.CASCADE, related_name="estimate")
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1)])
    days = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    scope = models.TextField(max_length=3000)
    updated_at = models.DateTimeField(auto_now=True)
