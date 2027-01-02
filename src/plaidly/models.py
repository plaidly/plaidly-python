"""Typed data models mirroring the Plaidly API contract.

All field names match the JSON wire format (snake_case) exactly, so a model
can be built straight from a decoded response body via ``Model.from_dict``.
Unknown fields are ignored so additive API changes never break the SDK.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any, Optional, TypeVar, Type

T = TypeVar("T")


def _filtered(cls: Type[T], data: dict[str, Any]) -> dict[str, Any]:
    known = {f.name for f in fields(cls)}
    return {k: v for k, v in data.items() if k in known}


@dataclass(frozen=True)
class PaymentMethod:
    """A chain/token/network selector on a payment session.

    ``method_id`` maps to the wire field ``methodID`` (0 = crypto, 1 = fiat).
    """

    method_id: int
    chain: str
    token: str
    network: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PaymentMethod":
        return cls(
            method_id=int(data.get("methodID", 0)),
            chain=str(data.get("chain", "")),
            token=str(data.get("token", "")),
            network=str(data.get("network", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "methodID": self.method_id,
            "chain": self.chain,
            "token": self.token,
            "network": self.network,
        }


@dataclass(frozen=True)
class PaymentSession:
    """A payment session returned by the Plaidly API.

    Statuses progress ``pending -> partial_paid -> paid -> finalizing ->
    confirmed -> completed`` with terminal failures ``expired``,
    ``failed`` and ``cancelled``.
    Treat ``completed`` or ``confirmed`` as success.
    """

    session_id: str
    merchant_id: str
    expected_amount: float
    received_amount: float
    address: str
    status: str
    metadata: dict[str, Any]
    expires_at: str
    created_at: str
    updated_at: str
    demo: bool
    payment_method: Optional[PaymentMethod] = None
    currency: Optional[str] = None
    payment_url: Optional[str] = None
    qr_data: Optional[str] = None
    explorer_url: Optional[str] = None
    completed_at: Optional[str] = None

    @property
    def is_paid(self) -> bool:
        """``True`` when the session reached a terminal success state."""
        return self.status in ("completed", "confirmed")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PaymentSession":
        pm = data.get("paymentMethod")
        return cls(
            session_id=str(data.get("session_id", "")),
            merchant_id=str(data.get("merchant_id", "")),
            expected_amount=float(data.get("expected_amount", 0) or 0),
            received_amount=float(data.get("received_amount", 0) or 0),
            address=str(data.get("address", "")),
            status=str(data.get("status", "")),
            metadata=dict(data.get("metadata") or {}),
            expires_at=str(data.get("expires_at", "")),
            created_at=str(data.get("created_at", "")),
            updated_at=str(data.get("updated_at", "")),
            demo=bool(data.get("demo", False)),
            payment_method=PaymentMethod.from_dict(pm) if isinstance(pm, dict) else None,
            currency=data.get("currency"),
            payment_url=data.get("payment_url"),
            qr_data=data.get("qr_data"),
            explorer_url=data.get("explorer_url"),
            completed_at=data.get("completed_at"),
        )


@dataclass(frozen=True)
class PaymentMethodInfo:
    """An enabled chain/token combination from ``GET /v1/payment_methods``."""

    chain: str
    network: str
    token: str
    display_name: str
    decimals: int
    kind: str
    min_amount: Optional[float] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PaymentMethodInfo":
        return cls(
            chain=str(data.get("chain", "")),
            network=str(data.get("network", "")),
            token=str(data.get("token", "")),
            display_name=str(data.get("display_name", "")),
            decimals=int(data.get("decimals", 0)),
            kind=str(data.get("kind", "")),
            min_amount=(
                float(data["min_amount"]) if data.get("min_amount") is not None else None
            ),
        )


@dataclass(frozen=True)
class Rate:
    """A USD spot rate from ``GET /v1/rates``."""

    symbol: str
    usd: float
    updated_at: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Rate":
        return cls(
            symbol=str(data.get("symbol", "")),
            usd=float(data.get("usd", 0) or 0),
            updated_at=str(data.get("updated_at", "")),
        )


@dataclass(frozen=True)
class Merchant:
    """A merchant returned by ``POST /v1/merchants`` or ``GET /v1/me``.

    ``api_key`` and ``webhook_secret`` are only populated on registration.
    """

    id: str
    name: str
    created_at: str
    email: Optional[str] = None
    api_key: Optional[str] = None
    webhook_url: Optional[str] = None
    webhook_secret: Optional[str] = None
    rate_limit_per_minute: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Merchant":
        return cls(**_filtered(cls, data))


@dataclass(frozen=True)
class Payout:
    """A payout returned by ``POST /v1/payouts`` or ``GET /v1/payouts/{id}``."""

    id: str
    merchant_id: str
    destination_address: str
    amount: float
    chain: str
    token_symbol: str
    network: str
    status: str
    requested_at: str
    tx_hash: Optional[str] = None
    sent_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Payout":
        return cls(
            id=str(data.get("id", "")),
            merchant_id=str(data.get("merchant_id", "")),
            destination_address=str(data.get("destination_address", "")),
            amount=float(data.get("amount", 0) or 0),
            chain=str(data["chain"]),
            token_symbol=str(data.get("token_symbol", "")),
            network=str(data.get("network", "")),
            status=str(data.get("status", "")),
            requested_at=str(data.get("requested_at", "")),
            tx_hash=data.get("tx_hash"),
            sent_at=data.get("sent_at"),
        )


@dataclass(frozen=True)
class Wallet:
    """A custodial wallet returned by the ``/v1/wallets`` endpoints."""

    id: str
    network: str
    address: str
    private_key_encrypted: str
    type: str
    created_at: str
    assigned_session_id: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Wallet":
        return cls(
            id=str(data.get("id", "")),
            network=str(data.get("network", "")),
            address=str(data.get("address", "")),
            private_key_encrypted=str(data.get("private_key_encrypted", "")),
            type=str(data.get("type", "")),
            created_at=str(data.get("created_at", "")),
            assigned_session_id=data.get("assigned_session_id"),
        )


@dataclass(frozen=True)
class Transaction:
    """An on-chain transaction from ``GET /v1/wallets/{id}/transactions``."""

    id: str
    tx_hash: str
    session_id: str
    network: str
    token_symbol: str
    amount: float
    detected_at: str
    confirmed: bool
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    block_number: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaction":
        return cls(
            id=str(data.get("id", "")),
            tx_hash=str(data.get("tx_hash", "")),
            session_id=str(data.get("session_id", "")),
            network=str(data.get("network", "")),
            token_symbol=str(data.get("token_symbol", "")),
            amount=float(data.get("amount", 0) or 0),
            detected_at=str(data.get("detected_at", "")),
            confirmed=bool(data.get("confirmed", False)),
            from_address=data.get("from_address"),
            to_address=data.get("to_address"),
            block_number=(
                int(data["block_number"])
                if data.get("block_number") is not None
                else None
            ),
        )
