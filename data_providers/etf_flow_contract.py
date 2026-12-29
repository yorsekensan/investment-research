"""Canonical provider-neutral contract for daily spot Bitcoin ETF flows.

Amounts are expressed in USD millions exactly as reported by the provider.
This module performs no network access and grants no upstream data rights.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class EtfFlowObservation:
    """One issuer or aggregate daily net-flow observation."""

    reporting_date: date
    provider: str
    fund: str
    net_flow_usd_m: Optional[Decimal]
    currency: str = "USD"
    unit: str = "USD millions"
    status: str = "reported"
    source_retrieved_at: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.provider.strip():
            raise ValueError("provider must not be empty")
        if not self.fund.strip():
            raise ValueError("fund must not be empty")
        if self.currency != "USD" or self.unit != "USD millions":
            raise ValueError("canonical ETF flow unit must be USD millions")
        if self.status not in {"reported", "not_reported", "incomplete"}:
            raise ValueError("unsupported observation status")
        if self.status == "reported" and self.net_flow_usd_m is None:
            raise ValueError("reported observation requires a numeric flow")
        if self.status != "reported" and self.net_flow_usd_m is not None:
            raise ValueError("unreported/incomplete observations must not carry a value")
