# flight-sources-mcp

MCP connector for the OpenSky flight-state feed. The SDK serves everything
over MCP: tools, prompts, skills, ontology resources and the data-source
declaration (`connector://resources`).

    pip install flight-sources-mcp
    flight-sources-mcp --transport stdio

Settings: `FLIGHT_SOURCES_BASE_URL` — the OpenSky Network state-feed base
(e.g. `https://opensky-network.org`). The anonymous tier is public: no token
is required.

Each state row becomes one `Fix` fact of the medulla geospatial-v1
vocabulary through the declared source mapping, with a deterministic fix
identity (registration plus the report time the source states) — the
connector never re-declares a domain class, models aircraft positions (never
people), leaves track joining to the engine, and holds no retention code of
its own. See `specs/flight-sources-mcp/`.
