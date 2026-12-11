# CONN-FLIGHT-SOURCES-MCP — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-FLIGHT-SOURCES-MCP-R001` | `tests/test_api_client.py::test_the_states_read_calls_the_document_endpoint` |
| T-002 | `CONN-FLIGHT-SOURCES-MCP-R001` | `tests/test_api_client.py::test_an_invalid_bounding_box_refuses` |
| T-003 | `CONN-FLIGHT-SOURCES-MCP-R001` | `tests/test_api_client.py::test_each_state_row_normalizes_into_one_fix` |
| T-004 | `CONN-FLIGHT-SOURCES-MCP-R001` | `tests/test_api_client.py::test_a_row_without_a_position_time_falls_back_to_the_sweep_time` |
| T-005 | `CONN-FLIGHT-SOURCES-MCP-R002` | `tests/test_api_client.py::test_the_declared_source_maps_onto_the_geospatial_fix_class` |
| T-006 | `CONN-FLIGHT-SOURCES-MCP-R003` | `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping` |
| T-007 | `CONN-FLIGHT-SOURCES-MCP-R004` | `tests/test_api_client.py::test_the_connector_never_tracks_a_person` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-FLIGHT-SOURCES-MCP-R001` | `CONN-FLIGHT-SOURCES-MCP-R001` (a partial, out-of-range or inverted box raises the typed-refusal `RefusalError` before any request; the contract names the codes) | n/a: the SDK client factory owns the missing base URL; the read needs no key | n/a: each read is stateless and holds no shared state | n/a: the read returns the whole document or raises; a row never half-normalizes | `CONN-FLIGHT-SOURCES-MCP-R001` (the fix identity is registration plus report time, so a repeat read mints no second identity when the row states a position time or a last contact) | n/a: the connector sets no timeout and no limit of its own | n/a: the feed is a public document and the surface is read-only | n/a: the connector stores nothing; the row layout follows the documented column order |
| `CONN-FLIGHT-SOURCES-MCP-R002` | n/a: the declaration takes no input | `CONN-FLIGHT-SOURCES-MCP-R001` (the declared tool must exist) | n/a: the declaration is immutable | n/a: the declaration loads whole or not at all | `CONN-FLIGHT-SOURCES-MCP-R001` (a stable `fix_id` makes a re-sweep idempotent for a row that states a time) | n/a: bounded sweeps belong to the SDK source lifecycle | n/a: the declaration holds no credential | `CONN-FLIGHT-SOURCES-MCP-R002` (the schema version and the hint pin the mapping) |
| `CONN-FLIGHT-SOURCES-MCP-R003` | n/a: the ontology takes no input | n/a: the ontology is a bundled file | n/a: the ontology is immutable | n/a: the file loads whole or not at all | n/a: serving is a pure read | n/a: no I/O beyond the bundled file | n/a: the ontology holds no credential | `CONN-FLIGHT-SOURCES-MCP-R003` (no domain class, so a vocabulary move never changes stored data) |
| `CONN-FLIGHT-SOURCES-MCP-R004` | n/a: the boundary takes no input | n/a: the boundary needs no dependency | n/a: the declarations are immutable | n/a: the declarations load whole | n/a: serving is a pure read | n/a: no I/O | `CONN-FLIGHT-SOURCES-MCP-R004` (no served declaration maps a person) | n/a: the boundary holds in every version |
| `CONN-FLIGHT-SOURCES-MCP-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-FLIGHT-SOURCES-MCP-R005` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |

## Row test entries

- `CONN-FLIGHT-SOURCES-MCP-R005`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
