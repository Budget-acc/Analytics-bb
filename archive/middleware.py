"""
ANALYTICS app only: block every change from the API, so the copied data can
only be read. Turned on by ANALYTICS_MODE=true in .env.
"""

from django.conf import settings
from django.http import JsonResponse

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}

# Write calls that must still work in the analytics app.
ALLOWED_PATH_PARTS = (
    "/auth/",                         # login, change password, wallet login, change secret password
    "/token/refresh/",
    "/admin-token/refresh/",
    "/admin-dashboard/",
    "/shop/shop-privacy-settings/",   # manage secret password (which screens ask for it)
)


class AnalyticsReadOnlyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.enabled = getattr(settings, "ANALYTICS_MODE", False)
        # Optional: more allowed paths from settings, e.g. ["/shop/shop-settings/"]
        extra = tuple(getattr(settings, "ANALYTICS_EXTRA_WRITE_PATHS", ()))
        self.allowed = ALLOWED_PATH_PARTS + extra

    def __call__(self, request):
        if (
            self.enabled
            and request.method not in SAFE_METHODS
            and not any(part in request.path for part in self.allowed)
        ):
            return JsonResponse(
                {
                    "status": "error",
                    "message": "This is the analytics app. Changes are not allowed.",
                    "data": None,
                    "dev_message": f"Read-only: {request.method} {request.path}",
                },
                status=403,
            )
        return self.get_response(request)