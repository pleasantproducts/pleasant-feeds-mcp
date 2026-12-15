# Pleasant Feeds — Hosted U.S. Public-Record MCP Servers

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-pleasantproducts-pleasant-feeds-mcp-38be174f/badge.svg)](https://www.tensorblock.co/mcp/servers/github-pleasantproducts-pleasant-feeds-mcp-38be174f)

Live, read-only **Streamable HTTP Model Context Protocol (MCP)** endpoints serving normalized U.S. federal, state, and municipal commercial public-record filings. **Zero API key required** for public search, territory coverage, and sample tools.

Operated by **Pleasant Products LLC** (`1500 N Grant St #11412, Denver, CO 80203`).

---

## Live Hosted MCP Endpoints (7 Verticals)

| Vertical | Hosted MCP Endpoint | Registry Manifest | Public Sources | Coverage |
|---|---|---|---|---|
| **New Clinic Feed** | `https://newclinicfeed.com/mcp` | `https://newclinicfeed.com/mcp/server.json` | CMS NPPES NPI-2 + NY State CON | 50 U.S. States |
| **Seasonal Hire Feed** | `https://seasonalhirefeed.com/mcp` | `https://seasonalhirefeed.com/mcp/server.json` | U.S. DOL FLAG H-2A & H-2B (direct employers) | 47 U.S. States |
| **Care Facility Feed** | `https://carefacilityfeed.com/mcp` | `https://carefacilityfeed.com/mcp/server.json` | CMS + 14 State Assisted-Living & Care Portals | 40 U.S. States |
| **Building Asset Feed** | `https://buildingassetfeed.com/mcp` | `https://buildingassetfeed.com/mcp/server.json` | EPA UST, NY DEC Spills, NYC DOB Elevators, TX TCEQ | 49 U.S. States |
| **Site Plan Feed** | `https://siteplanfeed.com/mcp` | `https://siteplanfeed.com/mcp/server.json` | 42 Legistar Planning Boards + Austin/Chicago/Seattle Permits | 23 U.S. States |
| **New Storefront Feed** | `https://newstorefrontfeed.com/mcp` | `https://newstorefrontfeed.com/mcp/server.json` | TX Comptroller + Major Metro Premises Licenses | 13 U.S. States |
| **Operating Raise Feed** | `https://operatingraisefeed.com/mcp` | `https://operatingraisefeed.com/mcp/server.json` | SEC EDGAR Form D (operating companies; funds stripped) | 30 U.S. States |

---

## Tools Exposed by Every Endpoint

1. `list_recent_filings` — List the newest normalized filings filtered by 2-letter U.S. state code and/or category (returns 3 unmasked proof records + masked preview summaries).
2. `search_filings` — Search recent commercial public-record filings by keyword (`query`), optionally narrowed by `state`.
3. `get_coverage_summary` — Live filing counts by U.S. state, phone coverage percentage, top categories, official public sources, and pricing plans.

---

## Quick Start

### 1. Claude Desktop / Cursor / Windsurf (`mcpServers` config)

Copy [`examples/claude_desktop_config.json`](examples/claude_desktop_config.json) or add any endpoint directly:

```json
{
  "mcpServers": {
    "new-clinic-feed": {
      "url": "https://newclinicfeed.com/mcp"
    },
    "seasonal-hire-feed": {
      "url": "https://seasonalhirefeed.com/mcp"
    },
    "building-asset-feed": {
      "url": "https://buildingassetfeed.com/mcp"
    }
  }
}
```

### 2. Direct JSON-RPC 2.0 (`curl`)

```bash
curl -s https://seasonalhirefeed.com/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "list_recent_filings",
      "arguments": {"state": "TX", "limit": 5}
    }
  }'
```

### 3. Zero-Dependency Python Example

```bash
python3 examples/query_mcp.py seasonalhirefeed TX
python3 examples/query_mcp.py newclinicfeed CA dental
```

---

## Automations, API & No-Code Connectors

- **OpenAPI 3.1 Specs:** `https://<domain>/openapi-public.json`
- **n8n Community Node:** [`n8n-nodes-pleasant-feeds`](https://www.npmjs.com/package/n8n-nodes-pleasant-feeds)
- **Apify Store Actor:** [`llfeed/pleasant-public-record-feeds`](https://apify.com/llfeed/pleasant-public-record-feeds)
- **Zapier Integration:** Available on every `/mcp-setup` page (`https://newclinicfeed.com/mcp-setup`)

## Data Provenance & License

All records originate from official U.S. federal, state, and municipal commercial public registries. Code examples in this repository are MIT-licensed by Pleasant Products LLC.
