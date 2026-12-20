"""Conserva el 404 del sitio cuando Reflex sirve el HTML de respaldo."""

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from website_frontend.content.blog_articles import BLOG_ARTICLES
from website_frontend.routes import Route

# El enum incluye patrones dinámicos; los artículos válidos salen del catálogo
# que emplea el blog, no de una segunda lista de slugs.
_PUBLIC_PAGES = frozenset(
    [route.value for route in Route if "[" not in route.value]
    + [f"{Route.BLOG.value}/{article.slug}" for article in BLOG_ARTICLES]
)


def preserve_not_found_status(app: ASGIApp) -> ASGIApp:
    """Mantiene el HTML de Reflex, pero no devuelve 200 para rutas inexistentes."""

    async def wrapped(scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or scope["method"] not in {"GET", "HEAD"}
            or (scope["path"].rstrip("/") or "/") in _PUBLIC_PAGES
        ):
            await app(scope, receive, send)
            return

        async def with_not_found_status(message: Message) -> None:
            # Solo corregir el fallback HTML exitoso. No tocar WebSockets,
            # sesiones, JSON, assets ni estados de error o redirección reales.
            if (
                message["type"] == "http.response.start"
                and message["status"] == 200
                and any(
                    name.lower() == b"content-type"
                    and value.split(b";", 1)[0].strip().lower() == b"text/html"
                    for name, value in message.get("headers", ())
                )
            ):
                message = {**message, "status": 404}
            await send(message)

        await app(scope, receive, with_not_found_status)

    return wrapped
