import pytest
from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from starlette.testclient import TestClient
from starlette.types import Receive, Scope, Send

from website_frontend.shared.http_status import preserve_not_found_status


async def _mock_reflex(scope: Scope, receive: Receive, send: Send) -> None:
    if scope["type"] == "websocket":
        await receive()
        await send({"type": "websocket.accept"})
        await send({"type": "websocket.send", "text": "unchanged"})
        await send({"type": "websocket.close", "code": 1000})
        return

    path = scope["path"]
    if path == "/ping":
        response: Response = JSONResponse({"status": "ok"})
    elif path == "/assets/client.js":
        response = Response("export {}", media_type="application/javascript")
    elif path == "/redirect":
        response = RedirectResponse("/blog")
    elif path == "/error/500":
        response = HTMLResponse("error", status_code=500)
    else:
        response = HTMLResponse("<html>Reflex HTML</html>")
    await response(scope, receive, send)


client = TestClient(preserve_not_found_status(_mock_reflex))


@pytest.mark.parametrize(
    "path", ["/", "/blog", "/blog/", "/blog/estructurar-api-net-saas", "/maintenance"]
)
def test_serves_existing_pages_without_changing_status(path: str) -> None:
    assert client.get(path).status_code == 200


@pytest.mark.parametrize(
    "path",
    [
        "/ruta-inexistente",
        "/blog/slug-inexistente",
        "/featured",
        "/openapi.json",
        "/docs",
    ],
)
def test_missing_document_returns_404_without_discarding_reflex_page(path: str) -> None:
    response = client.get(path)
    assert response.status_code == 404
    assert response.text == "<html>Reflex HTML</html>"
    assert client.head(path).status_code == 404


def test_leaves_json_assets_redirects_and_errors_as_served() -> None:
    assert client.get("/ping").json() == {"status": "ok"}
    assert client.get("/assets/client.js").status_code == 200
    assert client.get("/redirect", follow_redirects=False).status_code == 307
    assert client.get("/error/500").status_code == 500
    assert client.post("/_reflex/session", json={}).status_code == 200


def test_leaves_websocket_messages_unchanged() -> None:
    with client.websocket_connect("/_event") as connection:
        assert connection.receive_text() == "unchanged"
