# Contract — Geospatial live-feed family

Provider: scion-sdk SCION-SOURCE-INGEST-R018
Consumer: flight-sources-mcp CONN-FLIGHT-SOURCES-MCP-R003

## Wire shape

The source declaration and the `ontology_class` hint follow the geospatial live-feed family convention. The connector ontology adds only `FlightSyncRun` and `syncsStream`.

## Refusal codes

none. The connector declares `Fix`, a geospatial-v1 class, through the `ontology_class` hint.

## Authoritative types

- `flight_sources_mcp/connector_sources.py::SOURCES` and `SCHEMA_VERSION`.

## Test vectors

- `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping`
