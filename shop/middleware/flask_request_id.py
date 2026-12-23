"""Flask helpers to install X-Request-ID behaviour.

Usage:
    from flask import Flask
    from shop.middleware.flask_request_id import init_request_id_middleware

    app = Flask(__name__)
    init_request_id_middleware(app)

This installs before_request and after_request handlers that read X-Request-ID from
incoming request headers (case-insensitive) and ensure the same value is present on
all responses.
"""
from flask import request, g
from typing import Any
from shop.request_id import ensure_request_id


def init_request_id_middleware(app: Any) -> None:
    @app.before_request
    def _before_request():
        rid = ensure_request_id(request.headers)
        g.request_id = rid

    @app.after_request
    def _after_request(response):
        rid = getattr(g, "request_id", None)
        if not rid:
            rid = ensure_request_id({})
        response.headers["X-Request-ID"] = rid
        return response

    return None
