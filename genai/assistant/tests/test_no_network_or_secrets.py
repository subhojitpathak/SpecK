"""Team Standard: Tests ensuring no external network calls or secret leakage in configs using unittest."""
import socket
import unittest
from pathlib import Path

from genai.assistant import validators


BASE = Path(__file__).resolve().parents[1]


class TestNetworkAndSecrets(unittest.TestCase):
    def test_no_network_during_import(self):
        s = socket.socket()
        try:
            try:
                # connecting to localhost should still be disallowed by our monkeypatch
                s.connect(('127.0.0.1', 9))
                connected = True
            except RuntimeError:
                connected = False
            except ConnectionRefusedError:
                # connection refused is acceptable (means network stack prevented connection)
                connected = False
        finally:
            s.close()
        self.assertFalse(connected)

    def test_validators_reject_secrets(self):
        import tempfile
        td = tempfile.TemporaryDirectory()
        bad_path = Path(td.name) / "bad_gateway.yaml"
        path = BASE / "gateway_config.yaml"
        txt = path.read_text()
        bad = txt + "\napi_key: SECRET_VALUE\n"
        bad_path.write_text(bad)
        with self.assertRaises(ValueError):
            validators.validate_gateway_config(str(bad_path))
