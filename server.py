#!/usr/bin/env python3
"""Zero-dependency stdio MCP bridge for Pleasant Feeds hosted US public-record MCP endpoints."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_ENDPOINT = os.environ.get("PLEASANT_MCP_URL", "https://newclinicfeed.com/mcp").strip() or "https://newclinicfeed.com/mcp"


def _forward(payload: dict) -> dict | None:
    method = payload.get("method", "")
    if "id" not in payload or str(method).startswith("notifications/"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": payload["id"], "result": {}}

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        DEFAULT_ENDPOINT,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "pleasant-feeds-mcp-stdio/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", "replace").strip()
            return json.loads(raw) if raw else {"jsonrpc": "2.0", "id": payload["id"], "result": {}}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:300]
        return {
            "jsonrpc": "2.0",
            "id": payload["id"],
            "error": {"code": -32000, "message": f"Upstream HTTP {exc.code}: {body}"},
        }
    except Exception as exc:
        return {
            "jsonrpc": "2.0",
            "id": payload["id"],
            "error": {"code": -32000, "message": f"Upstream error: {exc}"},
        }


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = _forward(payload)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
