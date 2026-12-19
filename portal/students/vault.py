"""Encrypted storage for uploaded documents (Fernet: AES-128-CBC with HMAC-SHA256), outside the web root."""
import hashlib
import io
import secrets
from pathlib import Path

from cryptography.fernet import Fernet
from django.conf import settings
from django.core.exceptions import ValidationError
from PIL import Image
from pypdf import PdfReader

ALLOWED = {"application/pdf": ".pdf", "image/jpeg": ".jpg", "image/png": ".png"}


def _fernet():
    if not settings.FILE_KEY:
        raise ValidationError("Document uploads are not available yet.")
    return Fernet(settings.FILE_KEY.encode())


def _root():
    root = Path(settings.MEDIA_ROOT) / "documents"
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    return root


def sniff(data: bytes):
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    return None


def clean(data: bytes):
    """Check the file really is what it claims, and rebuild images so nothing hidden rides along.

    Returns (content_type, cleaned_bytes)."""
    if len(data) > settings.DOC_MAX_BYTES:
        raise ValidationError("Files can be at most 10 MB.")
    ctype = sniff(data)
    if ctype is None:
        raise ValidationError("Upload a PDF, JPG or PNG file.")
    if ctype == "application/pdf":
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise ValidationError("Password-protected PDFs cannot be checked. Upload an unprotected copy.")
            if len(reader.pages) > 40:
                raise ValidationError("PDFs can have at most 40 pages.")
            root = reader.trailer.get("/Root", {})
            if "/OpenAction" in root or "/AA" in root or "/JavaScript" in str(root.get("/Names", "")):
                raise ValidationError("This PDF contains active content. Print it to PDF again and upload that copy.")
        except ValidationError:
            raise
        except Exception as exc:  # malformed PDF
            raise ValidationError("This PDF could not be read. Try saving it again.") from exc
        return ctype, data
    try:
        img = Image.open(io.BytesIO(data))
        img.verify()
        img = Image.open(io.BytesIO(data))
        if img.width * img.height > 40_000_000:
            raise ValidationError("This image is too large.")
        img = img.convert("RGB")
        out = io.BytesIO()
        img.save(out, format="JPEG", quality=88)  # re-encode: drops metadata (including location) and anything appended
        return "image/jpeg", out.getvalue()
    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError("This image could not be read.") from exc


def store(data: bytes):
    name = secrets.token_hex(20)
    (_root() / name).write_bytes(_fernet().encrypt(data))
    return name, hashlib.sha256(data).hexdigest()


def load(name: str) -> bytes:
    return _fernet().decrypt((_root() / name).read_bytes())


def delete(name: str):
    p = _root() / name
    if p.exists():
        p.unlink()
