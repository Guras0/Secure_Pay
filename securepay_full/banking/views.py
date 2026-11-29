from decimal import Decimal
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect
from django.utils import timezone
from .forms import RegisterForm, AmountForm, TransferForm
from .models import Wallet, Transaction
from .fraud import assess_transfer_risk

def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "banking/home.html")

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Wallet.objects.create(user=user)
            login(request, user)
            messages.success(request, "Your SecurePay account has been created.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "banking/register.html", {"form": form})

@login_required
def dashboard(request):
    wallet, _ = Wallet.objects.get_or_create(user=request.user)
    recent = Transaction.objects.filter(user=request.user)[:8]
    return render(request, "banking/dashboard.html", {
        "wallet": wallet, "transactions": recent,
        "transaction_count": Transaction.objects.filter(user=request.user).count(),
    })

@login_required
def deposit(request):
    if request.method != "POST":
        return redirect("dashboard")
    form = AmountForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Enter a valid amount greater than £0.")
        return redirect("dashboard")
    amount = form.cleaned_data["amount"]
    with transaction.atomic():
        wallet, _ = Wallet.objects.get_or_create(user=request.user)
        wallet.balance += amount
        wallet.save(update_fields=["balance"])
        Transaction.objects.create(
            user=request.user, transaction_type=Transaction.DEPOSIT,
            amount=amount, risk_level=Transaction.LOW, status="COMPLETED"
        )
    messages.success(request, f"Demo deposit of £{amount:.2f} added.")
    return redirect("dashboard")

@login_required
def transfer(request):
    if request.method != "POST":
        return redirect("dashboard")
    form = TransferForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Enter a valid recipient and amount.")
        return redirect("dashboard")

    amount = form.cleaned_data["amount"]
    recipient_name = form.cleaned_data["recipient"].strip()
    if recipient_name.lower() == request.user.username.lower():
        messages.error(request, "You cannot transfer money to yourself.")
        return redirect("dashboard")

    recipient = User.objects.filter(username__iexact=recipient_name).first()
    if recipient is None:
        messages.error(request, "That recipient username does not exist.")
        return redirect("dashboard")

    recent_count = Transaction.objects.filter(
        user=request.user, transaction_type=Transaction.TRANSFER,
        created_at__gte=timezone.now() - timedelta(hours=1)
    ).count()
    risk, score = assess_transfer_risk(amount, recent_count)

    if risk == "HIGH":
        messages.error(request, f"Transfer blocked by the demo fraud rule (risk score {score}).")
        Transaction.objects.create(
            user=request.user, transaction_type=Transaction.TRANSFER,
            amount=amount, recipient=recipient.username, risk_level=risk,
            status="BLOCKED", note=f"Blocked by demo risk score {score}"
        )
        return redirect("dashboard")

    with transaction.atomic():
        sender_wallet, _ = Wallet.objects.get_or_create(user=request.user)
        recipient_wallet, _ = Wallet.objects.get_or_create(user=recipient)
        if sender_wallet.balance < amount:
            messages.error(request, "Insufficient balance.")
            return redirect("dashboard")
        sender_wallet.balance -= amount
        recipient_wallet.balance += amount
        sender_wallet.save(update_fields=["balance"])
        recipient_wallet.save(update_fields=["balance"])
        Transaction.objects.create(
            user=request.user, transaction_type=Transaction.TRANSFER,
            amount=amount, recipient=recipient.username, risk_level=risk,
            status="COMPLETED", note=f"Demo transfer to {recipient.username}"
        )
        Transaction.objects.create(
            user=recipient, transaction_type=Transaction.DEPOSIT,
            amount=amount, recipient=request.user.username, risk_level=risk,
            status="COMPLETED", note=f"Demo received from {request.user.username}"
        )

    if risk == "MEDIUM":
        messages.warning(request, f"Transfer completed, but flagged for review (risk score {score}).")
    else:
        messages.success(request, f"Demo transfer of £{amount:.2f} sent to {recipient.username}.")
    return redirect("dashboard")

@login_required
def transaction_history(request):
    qs = Transaction.objects.filter(user=request.user)
    search = request.GET.get("q", "").strip()
    risk = request.GET.get("risk", "").upper()
    kind = request.GET.get("type", "").upper()
    if search:
        qs = qs.filter(Q(recipient__icontains=search) | Q(note__icontains=search) | Q(status__icontains=search))
    if risk in {"LOW", "MEDIUM", "HIGH"}:
        qs = qs.filter(risk_level=risk)
    if kind in {"DEPOSIT", "TRANSFER"}:
        qs = qs.filter(transaction_type=kind)
    return render(request, "banking/history.html", {
        "transactions": qs, "search": search, "selected_risk": risk, "selected_type": kind
    })
