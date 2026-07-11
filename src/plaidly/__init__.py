"""Plaidly Python SDK — official client for the Plaidly crypto payment API."""

from .client import PlaidlyClient
from .errors import PlaidlyError
from .models import (
    Merchant,
    PaymentMethod,
    PaymentMethodInfo,
    PaymentSession,
    Payout,
    Rate,
    Transaction,
    Wallet,
)
from .webhook import (
    compute_signature,
    verify_webhook_signature,
)

__all__ = [
    "PlaidlyClient",
    "PlaidlyError",
    "Merchant",
    "PaymentMethod",
    "PaymentMethodInfo",
    "PaymentSession",
    "Payout",
    "Rate",
    "Transaction",
    "Wallet",
    "verify_webhook_signature",
    "compute_signature",
]
__version__ = "0.3.0"
