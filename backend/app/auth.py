"""PIN hashing. Phase 4 adds PIN checking, JWT tokens and lockout here.

bcrypt is a slow, salted one-way hash: you can check a PIN against the hash,
but you can't turn the hash back into the PIN. Each hash has its own random
salt, so two employees with the same PIN still get different hashes.
"""

import re

import bcrypt

PIN_PATTERN = re.compile(r"\d{4}")


def hash_pin(pin: str) -> str:
    """Return the bcrypt hash of a 4-digit PIN, as text for the pin_hash column."""
    if not PIN_PATTERN.fullmatch(pin):
        raise ValueError("PIN must be exactly 4 digits")
    return bcrypt.hashpw(pin.encode(), bcrypt.gensalt()).decode()
