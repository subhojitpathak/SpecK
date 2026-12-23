"""Team Standard: Pytest fixtures for genai assistant tests.

Sets a local file MLFLOW_TRACKING_URI, clears common secret env vars, and provides
temporary directories for tests.
"""
import os
import shutil
import socket
import pytest


@pytest.fixture(autouse=True)
def enforce_local_env(tmp_path, monkeypatch):
    # set mlflow to local file store
    mlruns = tmp_path / "mlruns"
    mlruns.mkdir()
    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"file://{mlruns}")
    # clear common secret env vars
    for v in [
        "DATABRICKS_TOKEN",
        "DATABRICKS_HOST",
        "AWS_SECRET_ACCESS_KEY",
        "AWS_ACCESS_KEY_ID",
        "GOOGLE_APPLICATION_CREDENTIALS",
        "AZURE_CLIENT_SECRET",
    ]:
        monkeypatch.delenv(v, raising=False)
    # prevent network socket creation for outbound connections by monkeypatching socket.socket
    real_socket = socket.socket

    class DisallowExternalSocket:
        def __init__(self, *args, **kwargs):
            # allow creation but track calls; actual connect will be disallowed
            self._s = real_socket(*args, **kwargs)

        def __getattr__(self, name):
            return getattr(self._s, name)

        def connect(self, *args, **kwargs):
            raise RuntimeError("Network connections are disabled during tests")

    monkeypatch.setattr(socket, "socket", DisallowExternalSocket)
    yield
    # cleanup - restore is automatic via monkeypatch
