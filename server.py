#!/usr/bin/env python3
"""Standalone, zero-dependency Python stdio MCP server for U.S. public-record commercial filings.

Implements the Model Context Protocol (JSON-RPC 2.0 over stdin/stdout) locally with
CSV/REST parsing, filtering, and catalog tools across 7 Pleasant Products LLC public-record verticals.
"""

from __future__ import annotations

import csv
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

SERVER_INFO = {
    "name": "pleasant-feeds-mcp",
    "version": "1.1.0",
}
PROTOCOL_VERSION = "2024-11-05"

VERTICALS: dict[str, dict[str, str]] = {
    "newclinicfeed": {
        "name": "New Clinic Feed",
        "domain": "newclinicfeed.com",
        "sources": "CMS NPPES NPI-2, PECOS, CLIA, NY/CA/CT State Outpatient Portals",
        "summary": "New outpatient medical, dental, optometry, med-spa, and pharmacy openings.",
    },
    "seasonalhirefeed": {
        "name": "Seasonal Hire Feed",
        "domain": "seasonalhirefeed.com",
        "sources": "U.S. DOL FLAG H-2A & H-2B, FMCSA Company Census, DOL OFLC Debarment",
        "summary": "Direct H-2A/H-2B seasonal employers, headcounts, fleet status, and debarment checks.",
    },
    "carefacilityfeed": {
        "name": "Care Facility Feed",
        "domain": "carefacilityfeed.com",
        "sources": "CMS Care Compare, PBJ, HCRIS, PECOS & State Assisted Living Portals",
        "summary": "Skilled nursing & assisted living openings, CMP fines, staffing, and ownership changes.",
    },
    "buildingassetfeed": {
        "name": "Building Asset Feed",
        "domain": "buildingassetfeed.com",
        "sources": "EPA UST/LUST, NY DEC Spills, NYC DOB Elevators, TX TCEQ",
        "summary": "Commercial underground storage tanks, spills, and building equipment compliance.",
    },
    "siteplanfeed": {
        "name": "Site Plan Feed",
        "domain": "siteplanfeed.com",
        "sources": "Municipal Legistar Planning Boards & EPA ICIS-NPDES Stormwater NOIs",
        "summary": "Pre-groundbreak commercial site plans, zoning hearings, and stormwater notices.",
    },
    "newstorefrontfeed": {
        "name": "New Storefront Feed",
        "domain": "newstorefrontfeed.com",
        "sources": "TX Comptroller & Municipal Commercial Buildout / Premises Permits",
        "summary": "New retail, restaurant, and commercial storefront buildout filings.",
    },
    "operatingraisefeed": {
        "name": "Operating Raise Feed",
        "domain": "operatingraisefeed.com",
        "sources": "SEC EDGAR Form D (Operating Companies Only; Pooled Funds Excluded)",
        "summary": "Fresh SEC Form D private capital raises by U.S. operating companies.",
    },
}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "list_verticals",
        "description": "List all 7 supported U.S. public-record commercial filing verticals, domains, and official government data sources.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "query_public_filings",
        "description": "Fetch and locally filter U.S. public-record filings for a vertical by 2-letter state code, category keyword, or entity search term. Uses public zero-PII CSV samples by default, or full authenticated JSON API when PLEASANT_API_KEY is configured.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vertical": {
                    "type": "string",
                    "enum": sorted(VERTICALS.keys()),
                    "description": "Target public-record vertical slug (e.g. newclinicfeed, seasonalhirefeed, carefacilityfeed).",
                },
                "state": {
                    "type": "string",
                    "description": "Optional 2-letter U.S. state abbreviation (e.g. TX, CA, FL, MI).",
                },
                "query": {
                    "type": "string",
                    "description": "Optional case-insensitive keyword filter matched against entity name, location, category, and notes.",
                },
                "limit": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 50,
                    "default": 10,
                    "description": "Maximum number of matching rows to return (1-50).",
                },
            },
            "required": ["vertical"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_vertical_coverage",
        "description": "Retrieve live coverage counts, active states, latest agency filing date, and open-dataset mirror links for a public-record vertical.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "vertical": {
                    "type": "string",
                    "enum": sorted(VERTICALS.keys()),
                    "description": "Target public-record vertical slug.",
                }
            },
            "required": ["vertical"],
            "additionalProperties": False,
        },
    },
]


def _http_get(url: str, *, headers: dict[str, str] | None = None, timeout: int = 20) -> str:
    req_headers = {"User-Agent": "pleasant-feeds-mcp/1.1.0"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _tool_list_verticals() -> dict[str, Any]:
    rows = [
        {"vertical": slug, **meta, "benchmarks_url": f"https://{meta['domain']}/benchmarks"}
        for slug, meta in VERTICALS.items()
    ]
    return {"count": len(rows), "verticals": rows}


def _tool_query_public_filings(args: dict[str, Any]) -> dict[str, Any]:
    slug = str(args.get("vertical") or "").strip().lower()
    if slug not in VERTICALS:
        raise ValueError(f"Unsupported vertical '{slug}'. Choose from: {', '.join(sorted(VERTICALS))}")
    meta = VERTICALS[slug]
    domain = meta["domain"]
    state = str(args.get("state") or "").strip().upper()[:2]
    query = str(args.get("query") or "").strip().lower()
    limit = max(1, min(50, int(args.get("limit") or 10)))

    api_key = os.environ.get("PLEASANT_API_KEY", "").strip()
    if api_key:
        params: dict[str, str] = {"limit": str(limit)}
        if state:
            params["state"] = state
        if query:
            params["q"] = query
        url = f"https://{domain}/api/v1/records?{urllib.parse.urlencode(params)}"
        payload = json.loads(_http_get(url, headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"}))
        records = payload.get("records", [])[:limit]
        return {
            "vertical": slug,
            "mode": "authenticated_api",
            "matched": len(records),
            "records": records,
        }

    csv_url = f"https://{domain}/samples/latest.csv?format=standard"
    if state:
        csv_url += f"&state={urllib.parse.quote(state)}"
    raw_csv = _http_get(csv_url)
    reader = csv.DictReader(io.StringIO(raw_csv))
    matched: list[dict[str, str]] = []
    for row in reader:
        if state:
            row_state = str(row.get("state") or row.get("State/Region") or "").strip().upper()
            if row_state and row_state != state:
                continue
        if query:
            blob = " ".join(str(v or "") for v in row.values()).lower()
            if query not in blob:
                continue
        matched.append({k: str(v or "") for k, v in row.items() if k})
        if len(matched) >= limit:
            break
    return {
        "vertical": slug,
        "mode": "public_csv_sample",
        "source_csv": csv_url,
        "matched": len(matched),
        "records": matched,
    }


def _tool_get_vertical_coverage(args: dict[str, Any]) -> dict[str, Any]:
    slug = str(args.get("vertical") or "").strip().lower()
    if slug not in VERTICALS:
        raise ValueError(f"Unsupported vertical '{slug}'. Choose from: {', '.join(sorted(VERTICALS))}")
    domain = VERTICALS[slug]["domain"]
    llms_txt = _http_get(f"https://{domain}/llms.txt")
    summary_lines = [
        ln.strip()
        for ln in llms_txt.splitlines()
        if ln.strip().startswith(("- Records indexed:", "- Latest agency filing date:", "- Active ", "- Categories:", "- Official public sources:", "- CERN Zenodo", "- Hugging Face", "- Kaggle"))
    ]
    return {
        "vertical": slug,
        "domain": domain,
        "coverage_facts": summary_lines,
        "benchmarks_url": f"https://{domain}/benchmarks",
        "status_url": f"https://{domain}/status",
    }


def handle_request(payload: dict[str, Any]) -> dict[str, Any] | None:
    method = str(payload.get("method") or "")
    if "id" not in payload or method.startswith("notifications/"):
        return None
    req_id = payload["id"]
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = payload.get("params") or {}
        tool_name = str(params.get("name") or "")
        args = params.get("arguments") or {}
        try:
            if tool_name == "list_verticals":
                out = _tool_list_verticals()
            elif tool_name == "query_public_filings":
                out = _tool_query_public_filings(args)
            elif tool_name == "get_vertical_coverage":
                out = _tool_get_vertical_coverage(args)
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(out, indent=2)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> int:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            continue
        resp = handle_request(payload)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
