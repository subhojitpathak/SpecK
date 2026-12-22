"""Health endpoint helpers for deviation-analytics service."""
import os
import importlib


def get_app_version() -> str:
    """Resolve the application version.

    Order:
    1. APP_VERSION environment variable
    2. package metadata via importlib.metadata.version('deviation-analytics')
    3. fallback to 'unknown'
    """
    try:
        v = os.getenv("APP_VERSION")
        if v:
            return v

        # try package metadata
        try:
            # importlib.metadata is in stdlib for Python 3.8+
            from importlib import metadata

            try:
                pkg_version = metadata.version("deviation-analytics")
                if pkg_version:
                    return pkg_version
            except Exception:
                # package not found or other metadata issue -> ignore and fallback
                pass
        except Exception:
            # older Python or other issue -> ignore and fallback
            pass

    except Exception as e:
        # On any unexpected error, print and fall through to fallback
        print("Error resolving app version:", e)

    return "unknown"


def health_payload() -> dict:
    """Return the health payload dict."""
    version = get_app_version() or "unknown"
    return {"status": "ok", "version": version}
