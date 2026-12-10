# CONN-FLIGHT-SOURCES-MCP — Quickstart

Governing spec: [spec.md](spec.md). The served proof is `tests/test_api_client.py::test_the_states_read_calls_the_document_endpoint`.

## Configure

1. Install the package with `uv sync`.
2. Set `FLIGHT_SOURCES_BASE_URL` to the OpenSky API base URL. The anonymous tier needs no key.

## Serve

The console script `flight-sources-mcp` starts the connector. It serves the tool `flight_sources_get_states` and the source `flight_opensky_states`.

## Prove

Run `uv run pytest -q tests/test_api_client.py`. The tests use a mock HTTP client and need no network.
