"""Secrets that the Console keeps in its own database, encrypted with a key made from CONSOLE_SECRET_KEY."""
import base64
import hashlib
import hmac

from cryptography.fernet import Fernet
from django.conf import settings


def _key(use: str) -> bytes:
    return hmac.new(settings.SECRET_KEY.encode(), f"lil-console:{use}".encode(), hashlib.sha256).digest()


def seal(text: str) -> str:
    return Fernet(base64.urlsafe_b64encode(_key("seal"))).encrypt(text.encode()).decode()


def unseal(token: str) -> str:
    return Fernet(base64.urlsafe_b64encode(_key("seal"))).decrypt(token.encode()).decode()


def digest(text: str) -> str:
    return hmac.new(_key("digest"), text.encode(), hashlib.sha256).hexdigest()
