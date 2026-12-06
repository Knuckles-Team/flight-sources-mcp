# CONN-FLIGHT-SOURCES-MCP — Flight Sources connector

Owner: flight-sources-mcp.

## Outcome

The flight connector serves the OpenSky Network state-feed surface over MCP:
one read tool per public feed operation, and one declared ingest source that
maps each state row onto the medulla geospatial-v1 `:Fix` class — so live
aircraft positions enter the world model through one vocabulary, with a
deterministic fix identity (registration plus the report time the source
states), the source's licence terms on the evidence spine, and no person as a
subject anywhere in the catalog. Consecutive fixes of one asset join its
`:Track` engine-side through `:hasFix`/`:fixSequence`; the connector holds no
track code of its own.

## Caller chain

A caller reads the feed through the served tool `flight_sources_get_states`
(`flight_sources_mcp/api_client.py`); the SDK serves one tool per `Api`
method and the declared source (`flight_sources_mcp/connector_sources.py`)
through `connector://resources`. Ingestion rides the SDK source lifecycle
(SCION-SOURCE-INGEST-R001: bounded extract, durable receipts, checkpoint
advance); the retention window for this high-cadence feed is a governed engine
fact (MEDULLA-GEOSPATIAL-R005) — the connector holds no retention code of its
own.

## Cross-repo seams

- Binds the medulla contract
  `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R002 shapes): the
  stream maps onto `:Fix` under rule 1 ("positions are fixes"); it never
  re-declares a domain class, and it never maps a person (rule 6).
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/
  geospatial-live-feed.md` (SCION-SOURCE-INGEST-R018): the source declaration
  and the `ontology_class` hint follow the geospatial live-feed family
  convention.
- Source follow-ons (not this landing): the GEV source list also names the
  adsb.lol bounded fallback and the adsbdb aircraft-type enrichment; each
  lands as its own row here or as its own connector, never inside this
  stream's mapping.

## Scope

In scope: the feed operations, the source mapping, the prompts, skills and
ontology bookkeeping of the flight surface.
Out of scope: server start, tests of SDK behavior, version files, container
rendering and gates (the SDK and pipelines own them); the geospatial
vocabulary itself (medulla); track joining and retention enforcement (the
engine); the adsb.lol/adsbdb follow-on sources.

## Why a new spec

No spec in this repository owns the flight operations, and no connector spec
owns the OpenSky state-feed surface. The geospatial vocabulary this connector
maps onto is owned by medulla (MEDULLA-GEOSPATIAL); the adapter family
convention is owned by scion-sdk (SCION-SOURCE-INGEST-R018). This spec owns
this connector's behavior against those contracts.
