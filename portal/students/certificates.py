"""Certificate issuance, the verifiable PDF, and Open Badges assertions.

A Certificate is issued automatically when a learner completes a course (Participation) or every
course in a path (Completion). The PDF carries the learner's legal name, what they did, the date, a
unique code and a QR that opens the public verification page. The same code backs an Open Badges
hosted assertion so the credential works in badge backpacks (Badgr, Canvas, LinkedIn import).
"""
from __future__ import annotations

import hashlib
import io

from django.conf import settings

from . import catalogue

# LIL design-system palette (hex), used in the PDF.
SAND = (0.984, 0.965, 0.933)
SAND2 = (0.953, 0.918, 0.859)
INK = (0.110, 0.169, 0.161)
INK_SOFT = (0.271, 0.329, 0.310)
TEAL = (0.055, 0.420, 0.400)
TEAL_DEEP = (0.039, 0.314, 0.298)
CORAL = (0.910, 0.451, 0.353)


# ---------------------------------------------------------------------------
# Issuance
# ---------------------------------------------------------------------------
def _title_for(subject_type: str, subject_id: str) -> str:
    if subject_type == "course":
        c = catalogue.by_id(subject_id)
        return c["title"] if c else subject_id
    p = catalogue.path_by_id(subject_id)
    return p["title"] if p else subject_id


def issue(student, kind: str, subject_type: str, subject_id: str):
    """Create the certificate if the learner doesn't already hold it. Returns (cert, created)."""
    from .models import Certificate

    cert, created = Certificate.objects.get_or_create(
        student=student, kind=kind, subject_type=subject_type, subject_id=subject_id,
        defaults={"subject_title": _title_for(subject_type, subject_id),
                  "recipient_name": student.full_name or student.display_name},
    )
    return cert, created


def issue_for_completions(student):
    """Issue every certificate the learner has now earned but doesn't yet hold. Idempotent.

    - a completed course           -> Certificate of Participation (course)
    - every course in an open path complete -> Certificate of Completion (path)
    Returns the list of newly created certificates.
    """
    done = {e.course_id for e in student.enrolments.filter(completed_at__isnull=False)}
    new = []
    for cid in done:
        cert, created = issue(student, "participation", "course", cid)
        if created:
            new.append(cert)
    for p in catalogue.all_paths():
        if p["status"] == "open" and p["courses"] and all(c in done for c in p["courses"]):
            cert, created = issue(student, "completion", "path", p["id"])
            if created:
                new.append(cert)
    return new


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
def _qr_png(url: str) -> io.BytesIO:
    import qrcode
    from qrcode.constants import ERROR_CORRECT_M

    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=10, border=0)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0A504C", back_color="#FBF6EE")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


_FONTS_READY = None


def _fonts():
    """Register the LIL brand fonts once; return (serif, sans, sans_bold, italic) face names.

    Falls back to the Helvetica base-14 faces if the brand TTFs aren't present, so a PDF is
    always produced.
    """
    global _FONTS_READY
    if _FONTS_READY is not None:
        return _FONTS_READY
    import os

    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    here = os.path.join(os.path.dirname(__file__), "fonts")
    faces = {"LIL-Serif": "Fraunces-600.ttf", "LIL-Sans": "Atkinson-400.ttf",
             "LIL-Sans-Bold": "Atkinson-700.ttf"}
    try:
        for name, fn in faces.items():
            pdfmetrics.registerFont(TTFont(name, os.path.join(here, fn)))
        _FONTS_READY = ("LIL-Serif", "LIL-Sans", "LIL-Sans-Bold", "LIL-Sans")
    except Exception:
        _FONTS_READY = ("Helvetica-Bold", "Helvetica", "Helvetica-Bold", "Helvetica-Oblique")
    return _FONTS_READY


def pdf(cert) -> bytes:
    """Render the certificate as a landscape A4 PDF (bytes)."""
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas

    serif, sans, sans_bold, italic = _fonts()
    W, H = landscape(A4)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))

    # Background + double border.
    c.setFillColorRGB(*SAND)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setStrokeColorRGB(*TEAL)
    c.setLineWidth(3)
    c.rect(12 * mm, 12 * mm, W - 24 * mm, H - 24 * mm, fill=0, stroke=1)
    c.setStrokeColorRGB(*CORAL)
    c.setLineWidth(1)
    c.rect(15 * mm, 15 * mm, W - 30 * mm, H - 30 * mm, fill=0, stroke=1)

    cx = W / 2
    # Wordmark.
    c.setFillColorRGB(*TEAL_DEEP)
    c.setFont(serif, 20)
    c.drawCentredString(cx, H - 32 * mm, "LEGAS INSTITUTE OF LEARNING")
    c.setFillColorRGB(*INK_SOFT)
    c.setFont(sans, 10.5)
    c.drawCentredString(cx, H - 39 * mm, "Free online technology learning")

    # Title.
    c.setFillColorRGB(*CORAL)
    c.setFont(serif, 30)
    c.drawCentredString(cx, H - 60 * mm, cert.get_kind_display().upper())

    # Body.
    c.setFillColorRGB(*INK_SOFT)
    c.setFont(sans, 13)
    c.drawCentredString(cx, H - 74 * mm, "This certifies that")
    c.setFillColorRGB(*INK)
    c.setFont(serif, 26)
    c.drawCentredString(cx, H - 88 * mm, cert.recipient_name or "Learner")
    c.setFillColorRGB(*INK_SOFT)
    c.setFont(sans, 13)
    c.drawCentredString(cx, H - 100 * mm, f"has {cert.verb}")
    c.setFillColorRGB(*TEAL_DEEP)
    c.setFont(serif, 18)
    c.drawCentredString(cx, H - 112 * mm, cert.subject_title)

    # Date + code.
    c.setFillColorRGB(*INK_SOFT)
    c.setFont(sans, 11)
    c.drawCentredString(cx, H - 126 * mm, f"Issued {cert.issued_at.strftime('%-d %B %Y')}  ·  Credential {cert.code}")

    # QR bottom-right → verification page.
    verify_url = f"{settings.PORTAL_URL}/verify/{cert.code}/"
    c.drawImage(ImageReader(_qr_png(verify_url)), W - 52 * mm, 20 * mm, 28 * mm, 28 * mm, mask="auto")
    c.setFont(sans, 8)
    c.setFillColorRGB(*INK_SOFT)
    c.drawRightString(W - 24 * mm, 17 * mm, "Scan to verify")

    # Honest footer (not a degree/diploma).
    c.setFont(italic, 8.5)
    c.drawString(24 * mm, 20 * mm, "This certificate records study at Legas Institute of Learning.")
    c.drawString(24 * mm, 16 * mm, "It is not a government-accredited degree or diploma. Verify at my.legasinstitute.com/verify")

    c.showPage()
    c.save()
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Open Badges (hosted, OB 2.0 — works in Badgr/Canvas/LinkedIn backpacks)
# ---------------------------------------------------------------------------
def _recipient_identity(email: str) -> dict:
    salt = hashlib.sha256(("lil-badge-salt:" + settings.SECRET_KEY).encode()).hexdigest()[:16]
    digest = hashlib.sha256((email.lower() + salt).encode()).hexdigest()
    return {"type": "email", "hashed": True, "salt": salt, "identity": "sha256$" + digest}


def issuer_json() -> dict:
    return {
        "@context": "https://w3id.org/openbadges/v2",
        "type": "Issuer",
        "id": f"{settings.PORTAL_URL}/badges/issuer.json",
        "name": "Legas Institute of Learning",
        "url": settings.SITE_URL,
        "email": "legasinstitute@gmail.com",
    }


def badgeclass_json(cert) -> dict:
    return {
        "@context": "https://w3id.org/openbadges/v2",
        "type": "BadgeClass",
        "id": f"{settings.PORTAL_URL}/badges/{cert.subject_type}/{cert.subject_id}.json",
        "name": f"{cert.get_kind_display()}: {cert.subject_title}",
        "description": f"Awarded for having {cert.verb} {cert.subject_title} at Legas Institute of Learning.",
        "image": f"{settings.PORTAL_URL}/static/portal/badge.png",
        "criteria": {"narrative": "Complete every mission and its hands-on task in the "
                                  f"{cert.subject_title} {cert.subject_type}, each checked on the learner's own machine."},
        "issuer": issuer_json(),
    }


def recipient_identity(cert) -> dict:
    """Kept on the certificate when the learner's account is gone."""
    return cert.recipient_identity or _recipient_identity(cert.student.user.email)


def assertion_json(cert) -> dict:
    url = f"{settings.PORTAL_URL}/verify/{cert.code}/badge.json"
    data = {
        "@context": "https://w3id.org/openbadges/v2",
        "type": "Assertion",
        "id": url,
        "recipient": recipient_identity(cert),
        "badge": badgeclass_json(cert),
        "issuedOn": cert.issued_at.isoformat(),
        "verification": {"type": "HostedBadge"},
        "evidence": f"{settings.PORTAL_URL}/verify/{cert.code}/",
    }
    if cert.revoked_at:
        data["revoked"] = True
        data["revocationReason"] = cert.revoked_reason or "revoked"
    return data
