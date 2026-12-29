"""Parser for a manually supplied Farside ETF-flow CSV export.

Intentionally contains no HTTP client, browser automation, scraping, or
Cloudflare workarounds. Use only a file the operator is permitted to process.
Farside's public page is not treated as an automated data licence.
"""
from __future__ import annotations

import csv
import io
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Optional

from data_providers.etf_flow_contract import EtfFlowObservation

PROVIDER = "Farside"
# Keep the legacy ARKB label for historical exports and TBIT for the current
# ticker. Farside's live table switched the displayed ticker to TBIT in 2026.
FUND_COLUMNS = (
    "IBIT", "FBTC", "BITB", "ARKB", "TBIT", "BTCO", "EZBC", "BRRR",
    "HODL", "BTCW", "GBTC", "BTC", "MSBT", "Total",
)


class FarsideFormatError(ValueError):
    """Raised when a supplied CSV does not match the expected table."""


def _parse_flow(raw: str) -> tuple[Optional[Decimal], str]:
    value = raw.strip()
    if not value or value in {"-", "—", "–", "N/A", "n/a"}:
        return None, "not_reported"
    negative = value.startswith("(") and value.endswith(")")
    if negative:
        value = value[1:-1].strip()
    value = value.replace(",", "").replace("$", "").replace(" ", "")
    value = re.sub(r"(?i)USD", "", value)
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise FarsideFormatError(f"invalid flow value: {raw!r}") from exc
    if negative:
        amount = -abs(amount)
    return amount, "reported"


def parse_farside_csv(csv_text: str, retrieved_at: Optional[str] = None) -> list[EtfFlowObservation]:
    """Parse manually supplied CSV into canonical issuer-level observations.

    A dash/blank remains null (not zero). The Total column is retained as a
    separate aggregate row and is not recomputed from issuer rows.
    """
    if not csv_text.strip():
        raise FarsideFormatError("CSV is empty")
    reader = csv.DictReader(io.StringIO(csv_text))
    if not reader.fieldnames:
        raise FarsideFormatError("CSV header is missing")
    normalized = {name.strip().lower(): name for name in reader.fieldnames if name}
    date_column = normalized.get("date")
    if not date_column:
        raise FarsideFormatError("expected a Date column")
    available = [normalized[name.lower()] for name in FUND_COLUMNS if name.lower() in normalized]
    if "total" not in {name.lower() for name in available}:
        raise FarsideFormatError("expected a Total column")

    observations: list[EtfFlowObservation] = []
    for line_no, row in enumerate(reader, start=2):
        raw_date = (row.get(date_column) or "").strip()
        if not raw_date:
            continue
        try:
            reporting_date = datetime.strptime(raw_date, "%b %d, %Y").date()
        except ValueError:
            try:
                reporting_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
            except ValueError as exc:
                raise FarsideFormatError(f"invalid date on CSV line {line_no}: {raw_date!r}") from exc
        for column in available:
            amount, status = _parse_flow(row.get(column) or "")
            observations.append(EtfFlowObservation(
                reporting_date=reporting_date,
                provider=PROVIDER,
                fund=column,
                net_flow_usd_m=amount,
                status=status,
                source_retrieved_at=retrieved_at,
            ))
    return observations
