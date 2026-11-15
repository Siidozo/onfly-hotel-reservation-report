
"""Política de status das reservas."""

from __future__ import annotations


def is_billable(status: str) -> bool:
    """Somente reservas confirmadas entram nos totais."""
    return status == "CONFIRMED"
