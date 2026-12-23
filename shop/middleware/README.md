X-Request-ID middleware examples

This folder contains lightweight examples demonstrating how to ensure every HTTP
response includes an X-Request-ID header. Two frameworks are shown: FastAPI and
Flask.

FastAPI

    from fastapi import FastAPI
    from shop.middleware.fastapi_request_id import RequestIDMiddleware

    app = FastAPI()
    app.add_middleware(RequestIDMiddleware)

Flask

    from flask import Flask
    from shop.middleware.flask_request_id import init_request_id_middleware

    app = Flask(__name__)
    init_request_id_middleware(app)

Both examples rely on shop.request_id.ensure_request_id to read the incoming
header (case-insensitive) or generate a UUIDv4 when missing.
