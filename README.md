# flight-sources-mcp

![PyPI - Version](https://img.shields.io/pypi/v/flight-sources-mcp)
![PyPI - License](https://img.shields.io/pypi/l/flight-sources-mcp)
![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/flight-sources-mcp)

> MCP connector for the OpenSky flight-state feed.

**Narrated overview:** [watch the video (about a minute)](https://github.com/Knuckles-Team/flight-sources-mcp/releases/download/video-0.1.0/final.mp4) ·
[poster frame](https://github.com/Knuckles-Team/flight-sources-mcp/releases/download/video-0.1.0/poster.png)

## Overview

The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

Each state row becomes one `Fix` fact of the medulla geospatial-v1
vocabulary through the declared source mapping, with a deterministic fix
identity (registration plus the report time the source states) — the
connector never redeclares a domain class, models aircraft positions (never
people), leaves track joining to the engine, and holds no retention code of
its own. See `specs/flight-sources-mcp/`.

## Tools

The SDK serves one tool per `Api` method of `flight_sources_mcp/api_client.py`, named `<prefix>_<method>`. Every tool is read-only.

| Tool | What it does |
|---|---|
| `flight_sources_get_states` | GET /api/states/all: read the OpenSky state feed, optionally bounded. |

## Data sources

Declared in `flight_sources_mcp/connector_sources.py` and served as `connector://resources`.

| Source | Tool | Record type |
|---|---|---|
| `flight_opensky_states` | `flight_sources_get_states` | `Fix` |

## Installation

```bash
pip install flight-sources-mcp
flight-sources-mcp --transport stdio
```

For HTTP, `flight-sources-mcp --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

| Variable | Kind |
|---|---|
| `FLIGHT_SOURCES_BASE_URL` | Endpoint |

`FLIGHT_SOURCES_BASE_URL` — the OpenSky Network state-feed base
(e.g. `https://opensky-network.org`). The anonymous tier is public: no token
is required.

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/flight-sources-mcp/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written.

## Development

```bash
uv sync --all-extras
uv run pytest
pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
