"""FastAPI-compatible middleware that ensures every response contains X-Request-ID.

Usage:
    from fastapi import FastAPI
    from shop.middleware.fastapi_request_id import RequestIDMiddleware

    app = FastAPI()
    app.add_middleware(RequestIDMiddleware)

The middleware reads X-Request-ID from the incoming request headers (case-insensitive)
and if missing generates a UUIDv4. The exact value is added to the response headers.
"""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from typing import Callable

from shop.request_id import ensure_request_id


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # starlette Request.headers is case-insensitive mapping
        request_id = ensure_request_id(request.headers)
        response = await call_next(request)
        # Ensure header is set on response
        response.headers.setdefault("X-Request-ID", request_id)
        return response
