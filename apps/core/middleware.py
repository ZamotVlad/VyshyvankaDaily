import re
from urllib.parse import urlsplit

from django.conf import settings
from django.http import HttpResponsePermanentRedirect


class CanonicalHostMiddleware:
    """301 на основний домен: www.<домен> та *.herokuapp.com (якщо задано CANONICAL_HOST)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.META.get("HTTP_HOST", "").split(":")[0].lower()
        target = None
        if host.startswith("www.") and host[4:] in settings.ALLOWED_HOSTS:
            target = host[4:]
        elif settings.CANONICAL_HOST and host.endswith(".herokuapp.com"):
            target = settings.CANONICAL_HOST
        if target:
            scheme = "https" if settings.SECURE_SSL_REDIRECT else request.scheme
            return HttpResponsePermanentRedirect(f"{scheme}://{target}{request.get_full_path()}")
        # /a//b -> /a/b: інакше адреса з подвійною косою віддає 404
        if "//" in request.path:
            path = re.sub(r"/{2,}", "/", request.path)
            query = request.META.get("QUERY_STRING")
            return HttpResponsePermanentRedirect(f"{path}?{query}" if query else path)
        return self.get_response(request)


class HideServerHeaderMiddleware:
    """
    Прибирає деталізацію версії із заголовка Server (ZAP/StackHawk:
    'Server Leaks Version Information'). Сам dev-сервер Django завжди
    підставляє власну версію - тут просто затираємо її на виході.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if "Server" in response:
            response["Server"] = "server"
        return response


# Umami Cloud шле події не на домен скрипта, а на окремі шлюзи.
UMAMI_CLOUD_GATEWAYS = ("https://gateway.umami.is", "https://api-gateway.umami.dev")


def _analytics_origins():
    """Домени Umami для CSP (скрипт, відправка подій) - лише коли статистику увімкнено."""
    if not settings.UMAMI_WEBSITE_ID:
        return "", ""
    parts = urlsplit(settings.UMAMI_SCRIPT_URL)
    script = f" {parts.scheme}://{parts.netloc}"
    connect = script
    if parts.netloc == "cloud.umami.is":
        connect += "".join(f" {o}" for o in UMAMI_CLOUD_GATEWAYS)
    return script, connect


class ContentSecurityPolicyMiddleware:
    """
    CSP: суворий для публічного сайту (script-src без unsafe-inline/
    unsafe-eval - головний захист від XSS). Для адмінки (/vd/...) -
    послаблений script-src, бо Unfold/Alpine.js вимагають unsafe-eval
    для роботи. Адмінка - єдиний користувач (власник), не публічний
    відвідувач, тому цей компроміс обмежений лише нею, не всім сайтом.
    """

    ADMIN_PREFIX = "/vd/"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        is_admin = request.path.startswith(self.ADMIN_PREFIX)
        analytics, analytics_connect = ("", "") if is_admin else _analytics_origins()
        script_src = (
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            if is_admin
            else f"script-src 'self'{analytics}; "
        )

        fonts = "style-src 'self' 'unsafe-inline'; font-src 'self'; "

        response["Content-Security-Policy"] = (
            "default-src 'self'; " + script_src + fonts + "img-src 'self' data:; "
            f"connect-src 'self'{analytics_connect}; "
            "frame-src 'self' https://www.youtube-nocookie.com; "
            "object-src 'none'; "
            "base-uri 'self'; "
            # Вхід через Google: форма переадресовує на його сторінку
            "form-action 'self' https://accounts.google.com; "
            "frame-ancestors 'none';"
        )

        response["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
        )
        return response


class SocialMetaMiddleware:
    """
    Доповнює <head> тегами Open Graph і X, яких сторінка сама не задала:
    og:title і og:description беруться з <title> і meta description.
    """

    HEAD_RE = re.compile(r"</head>", re.I)
    TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
    DESC_RE = re.compile(r'<meta name="description" content="([^"]*)"')
    OG_IMAGE_RE = re.compile(r'<meta property="og:image" content="([^"]*)"')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (
            response.status_code != 200
            or response.streaming
            or "text/html" not in response.get("Content-Type", "")
            or request.path.startswith("/vd/")
        ):
            return response
        html = response.content.decode(response.charset or "utf-8")
        head_end = self.HEAD_RE.search(html)
        if not head_end:
            return response
        head = html[: head_end.start()]
        title = self.TITLE_RE.search(head)
        desc = self.DESC_RE.search(head)
        image = self.OG_IMAGE_RE.search(head)
        values = {
            "og:title": " ".join(title.group(1).split()).replace('"', "&quot;") if title else "",
            "og:description": desc.group(1) if desc else "",
        }
        tags = []
        for prop in ("og:title", "og:description"):
            if values[prop] and f'property="{prop}"' not in head:
                tags.append(f'<meta property="{prop}" content="{values[prop]}">')
        if 'property="og:type"' not in head:
            tags.append('<meta property="og:type" content="website">')
        for name, prop in (("title", "og:title"), ("description", "og:description")):
            if f'name="twitter:{name}"' not in head:
                found = re.search(rf'<meta property="{prop}" content="([^"]*)"', head)
                value = found.group(1) if found else values[prop]
                if value:
                    tags.append(f'<meta name="twitter:{name}" content="{value}">')
        if image and 'name="twitter:image"' not in head:
            tags.append(f'<meta name="twitter:image" content="{image.group(1)}">')
        if not tags:
            return response
        html = head + "\n".join(tags) + "\n" + html[head_end.start() :]
        response.content = html.encode(response.charset or "utf-8")
        if response.has_header("Content-Length"):
            response["Content-Length"] = str(len(response.content))
        return response
