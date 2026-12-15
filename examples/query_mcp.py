#!/usr/bin/env python3
"""Zero-dependency example querying any Pleasant Feeds hosted MCP endpoint."""

from __future__ import annotations

import json
import sys
import urllib.request

DOMAINS = {
    "newclinicfeed": "newclinicfeed.com",
    "seasonalhirefeed": "seasonalhirefeed.com",
    "carefacilityfeed": "carefacilityfeed.com",
    "buildingassetfeed": "buildingassetfeed.com",
    "siteplanfeed": "siteplanfeed.com",
    "newstorefrontfeed": "newstorefrontfeed.com",
    "operatingraisefeed": "operatingraisefeed.com",
}


def call_mcp(feed: str, *, state: str = "", query: str = "", limit: int = 5) -> dict:
    domain = DOMAINS.get(feed.lower())
    if not domain:
        raise SystemExit(f"Unknown feed '{feed}'. Choose from: {', '.join(DOMAINS)}")
    if query.strip():
        tool_name = "search_filings"
        args = {"query": query.strip(), "state": state.upper(), "limit": limit}
    else:
        tool_name = "list_recent_filings"
        args = {"state": state.upper(), "limit": limit}
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": args},
    }
    req = urllib.request.Request(
        f"https://{domain}/mcp",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "pleasant-feeds-mcp-example/1.0"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


if __name__ == "__main__":
    feed_arg = sys.argv[1] if len(sys.argv) > 1 else "newclinicfeed"
    state_arg = sys.argv[2] if len(sys.argv) > 2 else "TX"
    query_arg = sys.argv[3] if len(sys.argv) > 3 else ""
    res = call_mcp(feed_arg, state=state_arg, query=query_arg)
    for item in (res.get("result") or {}).get("content") or []:
        print(item.get("text") or "")
