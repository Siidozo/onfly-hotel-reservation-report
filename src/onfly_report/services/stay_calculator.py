
"""Cálculo de noites ocupadas."""

from __future__ import annotations

from datetime import date


def calculate_room_nights(
    checkin: date,
    checkout: date,
    rooms: int
) -> int:
    """Calcula as noites entre check-in e checkout."""
    return (checkout - checkin).days * rooms
