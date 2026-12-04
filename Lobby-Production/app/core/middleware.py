from django.conf import settings
from django.shortcuts import redirect
from . import license

class LicenseMiddleware:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        if settings.LICENSE_REQUIRED and not request.path.startswith(("/static/", "/activate/")) and not license.status()[0]:
            return redirect("/activate/")
        return self.get_response(request)

class SecurityHeadersMiddleware:
    CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
           "connect-src 'self'; manifest-src 'self' data:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'")
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        r = self.get_response(request)
        r.headers.setdefault("Content-Security-Policy", self.CSP)
        r.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if request.user.is_authenticated and not request.path.startswith("/static/"): r.headers.setdefault("Cache-Control", "private, no-cache")
        return r
