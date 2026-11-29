from decimal import Decimal
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

class Wallet(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="wallet")
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("2500.00"))

    def __str__(self):
        return f"{self.user.username}: £{self.balance}"

class Transaction(models.Model):
    DEPOSIT = "DEPOSIT"
    TRANSFER = "TRANSFER"
    TYPES = [(DEPOSIT, "Deposit"), (TRANSFER, "Transfer")]

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    RISKS = [(LOW, "Low"), (MEDIUM, "Medium"), (HIGH, "High")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transactions")
    transaction_type = models.CharField(max_length=10, choices=TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    recipient = models.CharField(max_length=150, blank=True)
    risk_level = models.CharField(max_length=10, choices=RISKS, default=LOW)
    status = models.CharField(max_length=20, default="COMPLETED")
    note = models.CharField(max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.transaction_type} £{self.amount} - {self.user.username}"
