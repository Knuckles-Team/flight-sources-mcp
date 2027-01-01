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

## Cross-connector use cases

The onboarding video family follows the fleet's shared video pattern: every connector commits its own narration source and digest record, the explainer-video production skill renders it offline, and the hosting rule owned in pipelines publishes it as a release asset. The competency questions below answer the family's own surface; no cross-connector join enters the source.

### CQ-1 What does the connector video state?

- Join keys: none — the narration source joins no ontology classes; the scene content digest is the family's only identity.
- OWL: none — the family declares no properties and enters no vocabulary; the words are prose, not triples.
- SHACL: none — no shapes are declared; the bound test holds the JSON shape and the sentence ceilings instead.
- UQL: none — no graph queries exist; the surface is the README embed and the release asset.
- Source: `docs/video/script.json` — one sentence per beat; every sentence echoes a beat of this repository's README and the bound test proves the grounding.

### CQ-2 Where does the video publish and who hosts it?

- Join keys: none — publication joins no classes; the release asset URL is the stable identity.
- OWL: none — the hosting rule declares no ontology; it is a publication policy.
- SHACL: none — the release procedure gates the assets, not a graph; the bound test holds the embed vectors.
- UQL: none — no graph queries exist; consumers read the README link.
- Hosting rule: pipelines' video hosting rule (cited in prose above) — the video publishes as a release asset of the dedicated immutable `video-<version>` release; the Pages deploy carries zero video bytes.

### CQ-3 When does the video re-render?

- Join keys: none — the re-render rule keys on the scene content digest alone.
- OWL: none — the digest is a hash of the committed JSON, not an ontology record.
- SHACL: none — the digest check in the bound test is the only shape the record holds.
- UQL: none — no graph queries exist; the suite reads the record directly.
- Digest: the scene content digest recorded in `docs/video/digest.json` is the SHA-256 of the canonical JSON of the two scene sources, hashed in name order.

## Cross-repo seams

- Binds the medulla contract
  `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R002 shapes): the
  stream maps onto `:Fix` under rule 1 ("positions are fixes"); it never
  redeclares a domain class, and it never maps a person (rule 6).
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

## User Scenarios & Testing

### User Story 1 - Read live aircraft positions (Priority: P1)

An analyst agent reads the airborne aircraft of a region. It reports each position as the source reports it.

**Given** no box, **When** the agent calls `flight_sources_get_states`, **Then** the result holds the sweep time and one fix record per state row.

**Given** a box of four corners inside their ranges, **When** the agent calls the tool, **Then** the box and the window go to the feed as query parameters.

**Given** a partial, out-of-range or inverted box, **When** the agent calls the tool, **Then** the call raises the typed-refusal exception `RefusalError` that the contract names `PARTIAL_BOX`, `OUT_OF_RANGE_CORNER` or `INVERTED_BOX`, and it sends no request.

**Given** a row with no position time, **When** the tool normalizes it, **Then** the fix time falls back to the last contact, then to the sweep time.

### User Story 2 - Map positions onto the shared vocabulary (Priority: P2)

A graph owner wants each state row to enter the world model as one `Fix`. The owner wants no second copy of the class.

**Given** the source declaration, **When** the SDK loads it, **Then** it holds one stream that maps onto `Fix` through the `ontology_class` hint.

**Given** the connector ontology, **When** the SDK serves it, **Then** it declares only the sync-run class and its stream property.

### User Story 3 - Track aircraft, never people (Priority: P2)

A privacy reviewer checks that no stream maps onto a person class.

**Given** the sources, data locations and ontology, **When** the reviewer reads them, **Then** none holds a person class.

### Edge Cases

- A row with no position time and no last contact takes the sweep time as its fix time.
- A feed document with no `states` array returns an empty list.
- A box with equal min and max corners passes the guard; only a min corner above the max raises the `INVERTED_BOX` typed refusal.
- A row with neither a position time nor a last contact takes the sweep time, so a re-sweep gives it a new `fix_id`.
- ADS-B data may be incomplete, delayed or spoofed; the connector reports positions as reported.

## Requirements

- **FR-001**: The connector serves one read tool with the box guard and the fix normalization. Rows: CONN-FLIGHT-SOURCES-MCP-R001.
- **FR-002**: The declared source maps each state row onto `Fix`. Rows: CONN-FLIGHT-SOURCES-MCP-R002.
- **FR-003**: The connector ontology declares sync bookkeeping only. Rows: CONN-FLIGHT-SOURCES-MCP-R003.
- **FR-004**: The connector models aircraft and never a person. Rows: CONN-FLIGHT-SOURCES-MCP-R004.

## Success Criteria

- **SC-001**: An invalid box sends 0 requests, and a valid read returns 1 fix record per state row. Rows: CONN-FLIGHT-SOURCES-MCP-R001.
- **SC-002**: The declared source set holds 1 stream onto `Fix`, and the ontology holds 1 class. Rows: CONN-FLIGHT-SOURCES-MCP-R002, CONN-FLIGHT-SOURCES-MCP-R003.
- **SC-003**: Zero served declarations hold a person class. Rows: CONN-FLIGHT-SOURCES-MCP-R004.

## Assumptions

- The OpenSky anonymous tier serves the state document without a key.
- The SDK serves one tool per `Api` method and owns the client and the source lifecycle. The SDK also serves a ValueError as an invalid-params error without the contract code.
- The engine joins fixes into tracks and enforces retention; the connector does neither.

Cross-repo ID: PIPE-PAGES-R071 (pipelines' video hosting rule — the release-asset publication of CONN-FLIGHT-SOURCES-MCP-R007; it resolves against pipelines' main when its hosting PR merges).
