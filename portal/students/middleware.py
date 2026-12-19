class SecurityHeaders:
    """Strict browser policy: only our own scripts, styles and fonts; no framing; no third-party calls."""

    CSP = (
        "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; font-src 'self'; "
        "form-action 'self' https://id.legasinstitute.com https://learn.legasinstitute.com; "
        "frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", self.CSP)
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        if request.path.startswith(("/me", "/documents", "/onboarding", "/admin")):
            response["Cache-Control"] = "no-store"
        return response
