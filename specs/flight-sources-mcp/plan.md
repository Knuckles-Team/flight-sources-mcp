# CONN-FLIGHT-SOURCES-MCP — Plan

## Architecture

`flight_sources_mcp/api_client.py` holds one method per OpenSky feed
operation, with the bounding-box guard and the deterministic fix
normalization. `flight_sources_mcp/auth.py` builds the client from SDK
components (`NoAuth` — the anonymous tier is a public document). The SDK
`Connector` and `run` entry serve one tool per method, the prompts, skills,
ontology resources and the source declaration.

## Interfaces

Entry point `scion_sdk.connector`: `flight-sources-mcp = "flight_sources_mcp:connector"`.
Settings: `FLIGHT_SOURCES_BASE_URL`. Tools: `flight_sources_get_states`.
Source: `flight_opensky_states` → `Fix` (geospatial-v1).

## Reuse

Auth, TLS, delegation and retries: `scion_sdk.auth.client_factory`. Paging and
bounded extract: the SDK source lifecycle. The geospatial vocabulary and its
shapes: medulla geospatial-v1 (MEDULLA-GEOSPATIAL-R001/R002). The adapter
family convention: scion-sdk SCION-SOURCE-INGEST-R018/R018.1. The family
records (GeospatialFix and kin): scion-sdk `scion_sdk/geospatial/`.

## Decisions

- One read tool, not one tool per box: the bounding box and the time window
  are parameters of the one public document operation (never a dispatch tool).
- Fix identity is deterministic (registration + report time), so re-sweeps of
  one report never mint a second identity; arrival order is never identity.
- No track code: the engine joins consecutive fixes of one asset into its
  `:Track` through `:hasFix`/`:fixSequence` (mapping-contract rule 1).
- Bookkeeping-only ontology: the connector declares `FlightSyncRun`, never a
  second copy of `Fix` (the medulla mapping contract).
- No retention code: the window fact is governed engine-side (R005).
- Public documents need no token: `NoAuth`, no secret in source or config.
- The adsb.lol fallback and the adsbdb enrichment are follow-on rows, not a
  second mapping inside this stream (GEV source order: OpenSky is the primary
  worldwide snapshot).
