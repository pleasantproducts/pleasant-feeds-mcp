# Pleasant Feeds MCP Server (`pleasant-feeds-mcp`)

[![pleasant-feeds-mcp MCP server – quality and maintenance score on Glama](https://glama.ai/mcp/servers/pleasantproducts/pleasant-feeds-mcp/badges/card.svg)](https://glama.ai/mcp/servers/pleasantproducts/pleasant-feeds-mcp)

Standalone, zero-dependency Python **Model Context Protocol (MCP) server** (`server.py`) and Docker container (`Dockerfile`) for querying and filtering normalized U.S. public-record commercial filings across 7 regulatory verticals.

Runs locally over `stdio` (`stdin`/`stdout`) in Claude Desktop, Cursor, Windsurf, Cline, Zed, or Docker — **no API key required** for public zero-PII CSV samples and live coverage lookup (optional `PLEASANT_API_KEY` unlocks full authenticated REST API queries). Operated by **Pleasant Products LLC** (`1500 N Grant St #11412, Denver, CO 80203`).

---

## Standalone MCP Implementation

This repository contains the complete, self-contained MIT-licensed MCP server implementation:

- **`server.py`** — Implements the MCP JSON-RPC 2.0 protocol (`initialize`, `ping`, `tools/list`, `tools/call`) locally in pure Python 3.10+ stdlib (`csv`, `json`, `urllib`). Parses public CSV feeds, filters by state/keyword, and extracts live coverage metadata locally.
- **`Dockerfile`** — Minimal `python:3.12-slim` image running `python3 /app/server.py` over stdio.
- **`glama.json`** — Maintainer metadata.

---

## Tools Implemented in `server.py`

1. **`list_verticals`** — Returns the structured catalog of all 7 U.S. public-record verticals, domains, and official government data sources (pure local catalog).
2. **`query_public_filings`** — Fetches public zero-PII CSV feeds (`https://<domain>/samples/latest.csv?format=standard`) or authenticated REST records (`/api/v1/records` when `PLEASANT_API_KEY` is set) and runs local Python filtering by `vertical`, 2-letter `state`, `query` keyword, and `limit` (1–50).
3. **`get_vertical_coverage`** — Fetches and parses `https://<domain>/llms.txt` locally to return indexed record counts, latest agency filing dates, active states, and CERN Zenodo / Hugging Face / Kaggle mirror URLs.

---

## Supported Public-Record Verticals

| Vertical | Domain | Official Government Sources |
|---|---|---|
| `newclinicfeed` | `newclinicfeed.com` | CMS NPPES NPI-2, PECOS, CLIA, NY/CA/CT State Outpatient Portals |
| `seasonalhirefeed` | `seasonalhirefeed.com` | U.S. DOL FLAG H-2A & H-2B, FMCSA Company Census, DOL Debarment |
| `carefacilityfeed` | `carefacilityfeed.com` | CMS Care Compare, PBJ, HCRIS, PECOS & State Assisted Living Portals |
| `buildingassetfeed` | `buildingassetfeed.com` | EPA UST/LUST, NY DEC Spills, NYC DOB Elevators, TX TCEQ |
| `siteplanfeed` | `siteplanfeed.com` | Municipal Legistar Planning Boards & EPA ICIS-NPDES Stormwater NOIs |
| `newstorefrontfeed` | `newstorefrontfeed.com` | TX Comptroller & Municipal Commercial Buildout / Premises Permits |
| `operatingraisefeed` | `operatingraisefeed.com` | SEC EDGAR Form D (Operating Companies Only; Pooled Funds Excluded) |

---

## Quick Start

### Run with Python (Zero Dependencies)

```bash
git clone https://github.com/pleasantproducts/pleasant-feeds-mcp.git
cd pleasant-feeds-mcp
python3 server.py
```

### Run with Docker

```bash
docker build -t pleasant-feeds-mcp .
docker run -i --rm pleasant-feeds-mcp
```

### Claude Desktop / Cursor Configuration

```json
{
  "mcpServers": {
    "pleasant-feeds": {
      "command": "python3",
      "args": ["/path/to/pleasant-feeds-mcp/server.py"]
    }
  }
}
```

Optional environment variable: set `PLEASANT_API_KEY` to query full authenticated `/api/v1/records` results instead of public CSV samples.

---

## Open Benchmark Datasets & License

- **Open Datasets (Zero-PII):** [Hugging Face (`PleasantProducts`)](https://huggingface.co/PleasantProducts) · [Kaggle (`pleasantproducts`)](https://www.kaggle.com/pleasantproducts) · CERN Zenodo Permanent DOIs
- **License:** MIT (applies to the entire repository including `server.py`, `Dockerfile`, and example scripts — see [`LICENSE`](./LICENSE)).
