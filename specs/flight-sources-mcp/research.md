# CONN-FLIGHT-SOURCES-MCP — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Entry point: `pyproject.toml:21` binds the console script `flight-sources-mcp` to `scion_sdk.cli:serve`.
- Entry point: `pyproject.toml:25` binds the connector entry point to `flight_sources_mcp/__init__.py:8` (`connector`).
- Caller: the SDK serves `Api.get_states` at `flight_sources_mcp/api_client.py:69` as one tool.
- Caller: `flight_sources_mcp/auth.py:18` (`get_client`) builds the `Api` over the SDK client from `flight_sources_mcp/auth.py:10`.
- Caller: the SDK `load_declaration` reads `flight_sources_mcp/connector_sources.py:24` (`SOURCES`).
- Data store: none. `flight_sources_mcp/api_client.py:26` names the one feed path, and the connector stores nothing.
- Data store: `flight_sources_mcp/ontology/flight-sources.ttl:23` declares `FlightSyncRun`.
- Contract: `flight_sources_mcp/connector_contracts.py:29`, `:33` and `:37` declare the refusals `PARTIAL_BOX`, `OUT_OF_RANGE_CORNER` and `INVERTED_BOX`.
- Contract: `flight_sources_mcp/connector_contracts.py:54` declares the data location and `:63` the role.
- Contract: `contracts/geospatial-mapping.md:1` and `contracts/source-ingest-family.md:1` name the two seams.
- Guard: `flight_sources_mcp/api_client.py:85` holds the box guard and `:29` the fix identity.
- Existing row: `CONN-FLIGHT-SOURCES-MCP-R001`, `CONN-FLIGHT-SOURCES-MCP-R002`, `CONN-FLIGHT-SOURCES-MCP-R003` and `CONN-FLIGHT-SOURCES-MCP-R004`.
- Cross-repo row: `MEDULLA-GEOSPATIAL-R001` (vocabulary), `MEDULLA-GEOSPATIAL-R002` (shapes) and `MEDULLA-GEOSPATIAL-R005` (retention window).
- Cross-repo row: `SCION-SOURCE-INGEST-R001` (source lifecycle) and `SCION-SOURCE-INGEST-R018` (live-feed family).

## Assumptions

- A-1: The anonymous OpenSky tier needs no key. Status: resolved-by-fact `flight_sources_mcp/auth.py:12`. Decision: use `NoAuth`.
- A-2: A state row carries a position time in column 3 and a last contact in column 4. Status: resolved-by-fact `flight_sources_mcp/api_client.py:22`. Decision: fall back through both, then the sweep time.
- A-3: The fix identity is the aircraft address plus the report time. Status: resolved-by-fact `flight_sources_mcp/api_client.py:37`. Decision: the first row column serves as the registration in the identity.
- A-4: Track joining and retention are engine facts. Status: resolved-by-fact `flight_sources_mcp/connector_sources.py:1`. Decision: the connector holds no track or retention code.
- A-5: Licence refusal for a disallowed use class is engine-side. Status: decided D-1. Decision: the connector declares the terms in the spec and holds no refusal code for them.
- A-6: Equal min and max corners are a valid box. Status: resolved-by-fact `flight_sources_mcp/api_client.py:98`. Decision: only a min corner above the max refuses.

## Gap sweep

- crud: n/a: the surface is read-only and has no create, update or delete path
- consumers: CONN-FLIGHT-SOURCES-MCP-R002
- config: CONN-FLIGHT-SOURCES-MCP-R001
- docs: CONN-FLIGHT-SOURCES-MCP-R001
- observability: n/a: the SDK serves traces and metrics for each tool call, and the connector adds none
- security-privacy: CONN-FLIGHT-SOURCES-MCP-R004
- performance: CONN-FLIGHT-SOURCES-MCP-R001
- deploy: n/a: the SDK serves the connector and the service repository path deploys it
- non-goals: CONN-FLIGHT-SOURCES-MCP-R003

## Contradictions

- same-repo: none found against the rows of this repository
- cross-repo-index: none found; the index is absent locally, so the cited rows are checked by name only
- constitution: none found
- ecosystem-boundaries: none found; the engine owns tracks and retention
- C-1: The spec names the identity part a registration, while the code takes the first row column, the aircraft address. Resolution: decided D-2. Decision: the code is the fact, and the address serves as the registration.
- C-2: The service deploy note names `FLIGHT_SOURCES_TOKEN`, while the code needs no key. Resolution: decided D-3. Decision: the code is the fact, and the service note needs a fix in its own repository.

## Alternatives

- Add the adsb.lol fallback inside this stream. Rejected: each source maps on its own row, and a second mapping would blur the identity.
- Join fixes into tracks in the connector. Rejected: the engine joins tracks and one owner avoids drift.
- Enforce retention in the connector. Rejected: the window is a governed engine fact.
- Identity by arrival order. Rejected: a re-sweep would mint a second identity for one report.
- One tool per bounding box. Rejected: the box is a parameter of one document operation.

## Decisions

- D-1: Licence refusal for a disallowed use class stays in the engine.
- D-2: The code is the fact, and the aircraft address serves as the registration.
- D-3: The code is the fact for the token, and the service note needs its own fix.
- D-4: The connector keeps the contract codes as declared names and raises ValueError, because the SDK offers no code mapping. (Superseded by CONN-FLIGHT-SOURCES-MCP-R005: SDK 0.16 ships `RefusalError`, so the declared refusals now ride the typed-refusal exception and carry their codes.)
- D-5: The resolver claim rests on the connector source docstring and the cross-repo row, and the cross-repo index checks it later.

## SDK refusal mapping

Fact: the SDK invokes an `Api` method with no exception handler (`scion_sdk/mcp/_method_invoke.py:98-137`). The served middleware stack puts `TypedRefusalErrorHandlingMiddleware` first (`scion_sdk/mcp/middleware.py:125-128`). That class passes through only an exception with an integer `code` and a string `reason`, or a `PermissionError` (`scion_sdk/mcp/middleware.py:59-78`). A plain ValueError or TypeError falls to the stock handler, which returns the MCP error `-32602 Invalid params: <message>` (`fastmcp/server/middleware/error_handling.py:105-106`). The SDK reads `Refusal(code=...)` entries only to render the contract graph and to count declared refusals (`scion_sdk/surface_contracts/__init__.py:335-341`, `:565-570`). It maps no code onto a raised exception. The caller sees the message text and the invalid-params code, and never the contract code.

## Review

- Author: connector author agent
- Reviewer: independent reviewer agent
- R-1: The contract declares three refusal codes, yet the code raises a plain ValueError and the SDK never maps the codes. Closed by: decided D-4.
- R-2: R002 said a deployment whose use class the licence refuses refuses the stream, and no code or test does that. Closed by: CONN-FLIGHT-SOURCES-MCP-R002.
- R-3: Three citations pointed at the wrong lines: `get_client`, the client factory and `SOURCES`. Closed by: CONN-FLIGHT-SOURCES-MCP-R001.
- R-4: The repeat-read idempotency claim fails for a row with no time, whose identity takes the sweep time. Closed by: CONN-FLIGHT-SOURCES-MCP-R001.
- R-5: The contract text said the SDK resolver accepts `Fix`, and the installed SDK 0.15.1 holds no such resolver. Closed by: decided D-5.
- R-6: The rows said the SDK client sets the request timeout, and no cited code shows it. Closed by: CONN-FLIGHT-SOURCES-MCP-R001.
- The hosting rule and the digest reference implementation are owned in pipelines (PIPE-PAGES-R071): CONN-FLIGHT-SOURCES-MCP-R006 and CONN-FLIGHT-SOURCES-MCP-R007 consume them by reference; this connector commits the scene sources, the digest record and the README embed.
