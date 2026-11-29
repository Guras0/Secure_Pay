from django.contrib import admin
from .models import Wallet, Transaction

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance")

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("user", "transaction_type", "amount", "recipient", "risk_level", "status", "created_at")
    list_filter = ("transaction_type", "risk_level", "status", "created_at")
    search_fields = ("user__username", "recipient")
