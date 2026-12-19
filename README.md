# Pleasant Feeds MCP Server (`pleasant-feeds-mcp`)

Open-source, zero-dependency Python **stdio Model Context Protocol (MCP) server** (`server.py`) and Docker container (`Dockerfile`) that connects any local MCP client (Claude Desktop, Cursor, Windsurf, Cline, Zed) to Pleasant Products LLC's live U.S. public-record commercial filing feeds across 7 verticals.

**Zero API key required** for public search, territory coverage, and proof-record lookup tools. Operated by **Pleasant Products LLC** (`1500 N Grant St #11412, Denver, CO 80203`).

---

## Architecture & Implementation

This repository contains the complete, MIT-licensed stdio MCP bridge implementation:

- **`server.py`** — Zero-dependency Python 3.10+ stdio JSON-RPC 2.0 MCP server (`stdin`/`stdout`) forwarding `initialize`, `tools/list`, `tools/call`, and `ping` to the configured Pleasant Feeds Streamable HTTP MCP endpoint (`PLEASANT_MCP_URL`, defaulting to `https://newclinicfeed.com/mcp`).
- **`Dockerfile`** — Ready-to-run `python:3.12-slim` container image running `python3 /app/server.py` over stdio.
- **`glama.json`** — Glama directory maintainer manifest.
- **`examples/query_mcp.py`** — Standalone Python CLI helper for querying any vertical directly.

---

## Quick Start (Run Locally from Source or Docker)

### 1. Run with Python (Zero Dependencies)

```bash
git clone https://github.com/pleasantproducts/pleasant-feeds-mcp.git
cd pleasant-feeds-mcp
PLEASANT_MCP_URL=https://newclinicfeed.com/mcp python3 server.py
```

### 2. Run with Docker

```bash
docker build -t pleasant-feeds-mcp .
docker run -i --rm -e PLEASANT_MCP_URL=https://newclinicfeed.com/mcp pleasant-feeds-mcp
```

### 3. Configure in Claude Desktop / Cursor (`stdio` or Streamable HTTP)

**Option A — Local `stdio` server (`server.py`):**

```json
{
  "mcpServers": {
    "pleasant-feeds": {
      "command": "python3",
      "args": ["/path/to/pleasant-feeds-mcp/server.py"],
      "env": {
        "PLEASANT_MCP_URL": "https://newclinicfeed.com/mcp"
      }
    }
  }
}
```

**Option B — Direct Remote Streamable HTTP (no local runtime):**

```json
{
  "mcpServers": {
    "new-clinic-feed": {
      "url": "https://newclinicfeed.com/mcp"
    }
  }
}
```

---

## Supported Verticals (`PLEASANT_MCP_URL` Targets)

| Vertical | Endpoint URL | Public Sources | Live Coverage |
|---|---|---|---|
| **New Clinic Feed** | `https://newclinicfeed.com/mcp` | CMS NPPES NPI-2, PECOS, CLIA, NY/CA/CT State Portals | 40+ U.S. States |
| **Seasonal Hire Feed** | `https://seasonalhirefeed.com/mcp` | U.S. DOL FLAG H-2A/H-2B, FMCSA Census, DOL Debarment | 50 U.S. States |
| **Care Facility Feed** | `https://carefacilityfeed.com/mcp` | CMS Care Compare, PBJ, HCRIS, PECOS + State ALF Portals | 47 U.S. States |
| **Building Asset Feed** | `https://buildingassetfeed.com/mcp` | EPA UST/LUST, NY DEC Spills, NYC DOB Elevators, TX TCEQ | 50 U.S. States |
| **Site Plan Feed** | `https://siteplanfeed.com/mcp` | Municipal Legistar Planning Boards + EPA ICIS-NPDES NOIs | 31 U.S. States |
| **New Storefront Feed** | `https://newstorefrontfeed.com/mcp` | TX Comptroller + Municipal Commercial Buildout Permits | 10 Active Metros |
| **Operating Raise Feed** | `https://operatingraisefeed.com/mcp` | SEC EDGAR Form D (operating companies; pooled funds stripped) | 22+ U.S. States |

---

## Tools Exposed by `server.py`

1. `list_recent_filings` — List the newest normalized filings filtered by 2-letter U.S. state code and/or category.
2. `search_filings` — Full-text search across entity names, locations, categories, and filing summaries.
3. `get_coverage_stats` — Live state/category counts and freshness timestamps.

---

## Automations & Ecosystem

- **OpenAPI 3.1 Specs:** `https://<domain>/openapi-public.json`
- **n8n Community Node:** [`n8n-nodes-pleasant-feeds`](https://www.npmjs.com/package/n8n-nodes-pleasant-feeds)
- **Apify Store Actor:** [`llfeed/pleasant-public-record-feeds`](https://apify.com/llfeed/pleasant-public-record-feeds)
- **Open Benchmark Datasets:** [Hugging Face (`PleasantProducts`)](https://huggingface.co/PleasantProducts) · [Kaggle (`pleasantproducts`)](https://www.kaggle.com/pleasantproducts)

## License

The entire repository — including the `server.py` stdio MCP server implementation, `Dockerfile`, and example scripts — is **MIT-licensed** by Pleasant Products LLC (see [`LICENSE`](./LICENSE)). All underlying records originate from official U.S. federal, state, and municipal commercial public registries.
