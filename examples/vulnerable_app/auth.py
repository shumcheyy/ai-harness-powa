"""
Authentication helpers with intentional security flaws.
"""

import hashlib


def hash_password(password: str) -> str:
    """Hash a password using MD5.

    Intentional flaw: MD5 is cryptographically broken and unsuitable for passwords.
    """
    return hashlib.md5(password.encode()).hexdigest()


def check_password(password: str, password_hash: str) -> bool:
    """Check a password against a hash."""
    return hash_password(password) == password_hash


def generate_token(username: str) -> str:
    """Generate a session token.

    Intentional flaw: predictable token based only on username.
    """
    return f"token_{username}"
