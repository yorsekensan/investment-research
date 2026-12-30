"""Explicit operator gate for CryptoETF Free private-use deployment."""


def is_private_etf_use_confirmed(private_use_ack: bool, private_app_access_confirmed: bool) -> bool:
    """Require both terms acknowledgement and app-level private-access confirmation."""
    return private_use_ack is True and private_app_access_confirmed is True
