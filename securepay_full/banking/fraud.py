from decimal import Decimal

def assess_transfer_risk(amount: Decimal, recent_transfer_count: int = 0):
    """Simple teaching example. Real fraud systems need validated data and tested models."""
    score = 0
    if amount >= Decimal("2500"):
        score += 70
    elif amount >= Decimal("1800"):
        score += 40
    elif amount >= Decimal("1000"):
        score += 20

    if recent_transfer_count >= 3:
        score += 30

    if score >= 70:
        return "HIGH", score
    if score >= 30:
        return "MEDIUM", score
    return "LOW", score
