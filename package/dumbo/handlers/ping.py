"""Health check. Copy this file unchanged into any extension's handlers folder.

Register it as ``ping`` -> ``<package>.handlers.ping.Ping``. The extension
name comes from the package this module was imported as.
"""

import os
import platform
import socket
from datetime import datetime, timezone


def _extension_name() -> str:
    parts = __name__.split(".")
    if len(parts) >= 3 and parts[-1] == "ping" and parts[-2] == "handlers":
        return parts[-3]
    return parts[0] if parts else ""


def _public_payload(payload: dict) -> dict:
    hidden = ("token", "secret", "password", "authorization", "credential")
    kept = {}
    for key, value in payload.items():
        name = str(key).lower()
        if name.startswith("_") or any(part in name for part in hidden):
            continue
        kept[key] = value
    return kept


class Ping:
    """Report which extension answered and where this process is running."""

    def describe(self, payload=None):
        extension = _extension_name()
        return {
            "title": "Ping",
            "description": f"Check that {extension} is running.",
            "goal": f"Check that {extension} is running.",
            "instructions": (
                "Returns the extension that answered and the process it is "
                "running in. Does not read or write data."
            ),
            "input_schema": {"type": "object", "additionalProperties": True},
            "output_schema": {"type": "object"},
        }

    def run(self, payload):
        payload = payload if isinstance(payload, dict) else {}
        extension = _extension_name()
        requested = str(payload.get("tool") or payload.get("extension") or "").strip()
        site = (
            os.environ.get("WEBSITE_SITE_NAME")
            or os.environ.get("AWS_LAMBDA_FUNCTION_NAME")
            or ""
        )
        return {
            "success": True,
            "message": f"pong from {extension}",
            "extension": extension,
            "requested": requested,
            "handler": "ping",
            "module": __name__,
            "peer_id": os.environ.get("PEER_ID") or "",
            "environment": os.environ.get("ENV_NAME") or os.environ.get("WL_NAME") or "",
            "cloud": os.environ.get("CLOUD") or "",
            "site": site,
            "hostname": socket.gethostname(),
            "pid": os.getpid(),
            "python": platform.python_version(),
            "time": datetime.now(timezone.utc).isoformat(),
            "portfolio": payload.get("portfolio") or "",
            "org": payload.get("org") or "",
            "echo": _public_payload(payload),
        }
