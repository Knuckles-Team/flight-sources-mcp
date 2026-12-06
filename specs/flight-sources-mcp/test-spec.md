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
