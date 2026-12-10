# Contract — Geospatial vocabulary mapping

Provider: medulla MEDULLA-GEOSPATIAL-R001
Consumer: flight-sources-mcp CONN-FLIGHT-SOURCES-MCP-R002

## Wire shape

The stream `flight_opensky_states` maps each state row onto the geospatial-v1 `Fix` class through the `ontology_class` hint. The fields are `geoLatitude`, `geoLongitude`, `observedAt`, `geoAltitudeMetres`, `courseOverGround` and `speedOverGround`. The record id is `fix_id`.

## Refusal codes

none. The connector refuses no record at this seam; the engine owns track joining and retention.

## Authoritative types

- `flight_sources_mcp/connector_sources.py::SOURCES`.
- `flight_sources_mcp/ontology/flight-sources.ttl` holds the sync-run class only.

## Test vectors

- `tests/test_api_client.py::test_the_declared_source_maps_onto_the_geospatial_fix_class`
- `tests/test_api_client.py::test_the_connector_never_tracks_a_person`
