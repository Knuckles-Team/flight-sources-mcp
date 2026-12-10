# CONN-FLIGHT-SOURCES-MCP — Plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`flight_sources_mcp/api_client.py` holds one method per OpenSky feed operation, with the bounding-box guard and the deterministic fix normalization. `flight_sources_mcp/auth.py` builds the client from SDK components (`NoAuth`; the anonymous tier is a public document). `flight_sources_mcp/connector_sources.py` declares one ingest source that maps onto `Fix`. The SDK `Connector` and `run` entry serve one tool per method, the prompts, skills, ontology resources and the source declaration.

## Technical Context

- **Language/Version**: Python 3.12 or newer (the repository standard).
- **Primary Dependencies**: `scion-sdk` (connector, auth, ingest declaration, surface contracts) and `fastmcp` through the SDK.
- **Storage**: none.
- **Testing**: `pytest` with a mock HTTP client in `tests/test_api_client.py`; 60 s per-test timeout in `pytest.ini`.
- **Target Platform**: Linux console script over stdio, plus the published container image.
- **Project Type**: connector library with a console entry point.
- **Performance Goals**: one feed read per call; the connector sets no timeout of its own.
- **Constraints**: read-only; no credential; one declared source; no track or retention code.
- **Scale/Scope**: one tool, one source, one ontology class.

## Constitution Check

- R-I. One external system: pass. The connector wraps the OpenSky state feed only.
- R-II. One tool per API operation: pass. `Api.get_states` is the one operation and the one tool.
- R-III. The SDK is the only dependency: pass. Auth, TLS, retries and the source lifecycle come from the SDK.
- Organization limits: pass. The connector sets no numeric limit of its own.

## Project Structure

```text
flight_sources_mcp/
  __init__.py            existing: the Connector value
  api_client.py          existing: Api.get_states, _fix_id, _state_record
  auth.py                existing: SDK client factory, NoAuth
  connector_contracts.py existing: tool contract, refusals, data location
  connector_sources.py   existing: SOURCES, one Fix stream
  ontology/flight-sources.ttl  existing: sync bookkeeping ontology
  prompts/ skills/       existing: served content
tests/test_api_client.py existing: all bound tests
```

## Phase 0: Research

Unknowns existed and are resolved in [research.md](research.md): the fix identity, the box refusals and the licence and retention owners.

## Phase 1: Design

Written to [quickstart.md](quickstart.md) (the served proof path) and [contracts/](contracts/) (the two seams).

1. **Owner.** This repository owns every row. Medulla owns the vocabulary, tracks and retention; the SDK owns the source lifecycle.
2. **Cohesion.** The box guard and the normalization live beside the read. The source mapping and the ontology change for other reasons and stay apart.
3. **Dependency direction.** Package code imports the SDK and the standard library only. No upward dependency exists.
4. **Interface depth.** The public surface is `Api.get_states`. The design adds none; it uses concrete code with one call site per helper.
5. **Special cases.** The fix time falls back through one expression: position time, last contact, sweep time. No branch patches one symptom.
6. **State.** none: the connector holds no lifecycle. The sync-run class in the ontology is bookkeeping the SDK owns.
7. **Environment.** The deployment varies `FLIGHT_SOURCES_BASE_URL`. `flight_sources_mcp/auth.py` is the one configuration reader.

Decisions:

- One read tool. The box and the window are parameters of the one document operation.
- The fix identity is registration plus report time, so a re-sweep mints no second identity.
- No track code. The engine joins fixes into tracks.
- The ontology declares bookkeeping only, never a second copy of `Fix`.
- No retention code. The engine governs the window.
- The public document needs no token, so `NoAuth` holds no secret.
- The adsb.lol fallback and the adsbdb enrichment are follow-on rows, not part of this stream.

## Phase 2: Task approach

Producer first: the tool (T001), then the source mapping (T002) and the ontology (T003), then the ethics boundary (T004). Each task lands with its bound test.

## Complexity Tracking

none. The check passed.

## Build contract

Gates: `ruff`, `pytest -q` with the 60 s per-test timeout, and the pre-commit wave of `.pre-commit-config.yaml`. Code shapes: one `Api` method per operation, declarations as data, no copy of an SDK capability.

## Production caller chain

Console script `flight-sources-mcp` (`pyproject.toml:21`) starts `scion_sdk.cli:serve`. It loads `flight_sources_mcp/__init__.py::connector` through the entry point at `pyproject.toml:25`. The SDK serves `Api.get_states` from `flight_sources_mcp/api_client.py:69`, builds the client through `flight_sources_mcp/auth.py::get_client`, and reads `SOURCES` from `flight_sources_mcp/connector_sources.py`.

## Cross-repo seams

- `MEDULLA-GEOSPATIAL-R001`, owned by medulla: the vocabulary seam. This repository's rows are `CONN-FLIGHT-SOURCES-MCP-R002` and `CONN-FLIGHT-SOURCES-MCP-R004`. See [contracts/geospatial-mapping.md](contracts/geospatial-mapping.md).
- `SCION-SOURCE-INGEST-R018`, owned by scion-sdk: the live-feed family seam. This repository's row is `CONN-FLIGHT-SOURCES-MCP-R003`. See [contracts/source-ingest-family.md](contracts/source-ingest-family.md).
