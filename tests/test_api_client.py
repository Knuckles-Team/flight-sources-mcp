"""Tests of the flight client logic and its declarations. SDK behavior is tested by the SDK plugin."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from scion_sdk.exceptions import RefusalError

from flight_sources_mcp.api_client import Api
from flight_sources_mcp.connector_contracts import LOCATIONS
from flight_sources_mcp.connector_sources import SOURCES

PKG = Path(__file__).resolve().parents[1] / "flight_sources_mcp"

# One documented OpenSky state row: registration, callsign, country, position
# time, last contact, longitude, latitude, baro altitude, on-ground flag,
# velocity, true track, vertical rate, sensors, geometric altitude.
_ROW = [
    "a1b2c3",
    "KLM123",
    "Netherlands",
    1700000100,
    1700000200,
    4.9,
    52.3,
    11000.0,
    False,
    230.0,
    95.0,
    0.0,
    [1, 2, 3],
    11200.0,
]


def _source_entries(sources: tuple[dict[str, Any], ...]) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for declaration in sources:
        for value in declaration.values():
            if isinstance(value, list):
                entries.extend(entry for entry in value if isinstance(entry, dict))
    return entries


# spec: CONN-FLIGHT-SOURCES-MCP-R001
@pytest.mark.spec("CONN-FLIGHT-SOURCES-MCP-R001")
def test_the_states_read_calls_the_document_endpoint() -> None:
    http = MagicMock()
    http.get.return_value.json.return_value = {"time": 1700000000, "states": []}
    api = Api(http)

    document = api.get_states()

    http.get.assert_called_once_with("/api/states/all", params={})
    assert document == {"time": 1700000000, "states": []}


# spec: CONN-FLIGHT-SOURCES-MCP-R001
@pytest.mark.spec("CONN-FLIGHT-SOURCES-MCP-R001")
@pytest.mark.parametrize(
    ("kwargs", "reason"),
    [
        ({"lamin": 50.0}, "PARTIAL_BOX"),
        ({"lamin": 50.0, "lomin": 3.0, "lamax": 55.0}, "PARTIAL_BOX"),
        (
            {"lamin": 91.0, "lomin": 3.0, "lamax": 92.0, "lomax": 4.0},
            "OUT_OF_RANGE_CORNER",
        ),
        (
            {"lamin": 50.0, "lomin": 181.0, "lamax": 55.0, "lomax": 182.0},
            "OUT_OF_RANGE_CORNER",
        ),
        (
            {"lamin": 55.0, "lomin": 3.0, "lamax": 50.0, "lomax": 4.0},
            "INVERTED_BOX",
        ),
        (
            {"lamin": 50.0, "lomin": 4.0, "lamax": 55.0, "lomax": 3.0},
            "INVERTED_BOX",
        ),
    ],
)
def test_an_invalid_bounding_box_refuses(kwargs: dict[str, float], reason: str) -> None:
    with pytest.raises(RefusalError) as caught:
        Api(MagicMock()).get_states(**kwargs)
    assert caught.value.reason == reason


# spec: CONN-FLIGHT-SOURCES-MCP-R001
@pytest.mark.spec("CONN-FLIGHT-SOURCES-MCP-R001")
def test_each_state_row_normalizes_into_one_fix() -> None:
    http = MagicMock()
    http.get.return_value.json.return_value = {"time": 1700000000, "states": [_ROW]}
    api = Api(http)

    document = api.get_states(lamin=50.0, lomin=3.0, lamax=55.0, lomax=4.0)

    (fix,) = document["states"]
    assert fix["fix_id"] == "a1b2c3:1700000100"
    assert fix["icao24"] == "a1b2c3"
    assert fix["callsign"] == "KLM123"
    assert fix["latitude"] == 52.3
    assert fix["longitude"] == 4.9
    assert fix["geo_altitude_metres"] == 11200.0
    assert fix["true_track_degrees"] == 95.0
    assert fix["velocity_metres_per_second"] == 230.0
    assert fix["time"] == 1700000100
    http.get.assert_called_once_with(
        "/api/states/all",
        params={"lamin": 50.0, "lomin": 3.0, "lamax": 55.0, "lomax": 4.0},
    )


# spec: CONN-FLIGHT-SOURCES-MCP-R001
@pytest.mark.spec("CONN-FLIGHT-SOURCES-MCP-R001")
def test_a_row_without_a_position_time_falls_back_to_the_sweep_time() -> None:
    row = [*(_ROW[:3]), None, 1700000200, *_ROW[5:]]
    http = MagicMock()
    http.get.return_value.json.return_value = {"time": 1700000000, "states": [row]}

    document = Api(http).get_states()

    (fix,) = document["states"]
    assert fix["fix_id"] == "a1b2c3:1700000200"
    assert fix["time"] == 1700000200


# spec: CONN-FLIGHT-SOURCES-MCP-R002
@pytest.mark.spec("CONN-FLIGHT-SOURCES-MCP-R002")
def test_the_declared_source_maps_onto_the_geospatial_fix_class() -> None:
    (entry,) = _source_entries(SOURCES)

    assert entry["record_type"] == "Fix"
    assert entry["id_field"] == "fix_id"
    assert entry["records_path"] == "states"
    assert entry["title_field"] == "callsign"
    assert entry["tool"] == "flight_sources_get_states"
    assert entry["mapping"]["ontology_class"] == "Fix"
    assert entry["mapping"]["fields"] == {
        "geoLatitude": "latitude",
        "geoLongitude": "longitude",
        "observedAt": "time",
        "geoAltitudeMetres": "geo_altitude_metres",
        "courseOverGround": "true_track_degrees",
        "speedOverGround": "velocity_metres_per_second",
    }


# spec: CONN-FLIGHT-SOURCES-MCP-R003
@pytest.mark.spec("CONN-FLIGHT-SOURCES-MCP-R003")
def test_the_ontology_declares_only_sync_bookkeeping() -> None:
    body = (PKG / "ontology" / "flight-sources.ttl").read_text(encoding="utf-8")

    assert ":FlightSyncRun a owl:Class" in body
    assert "rdfs:subClassOf core:Event" in body
    for domain_class in (
        ":Fix a",
        ":Aircraft a",
        ":Track a",
        ":Vessel a",
        ":Person a",
    ):
        assert domain_class not in body, f"the connector redeclares {domain_class}"


# spec: CONN-FLIGHT-SOURCES-MCP-R004
@pytest.mark.spec("CONN-FLIGHT-SOURCES-MCP-R004")
def test_the_connector_never_tracks_a_person() -> None:
    for entry in _source_entries(SOURCES):
        assert "person" not in entry["record_type"].lower()
        assert "person" not in entry["mapping"]["ontology_class"].lower()
    for location in LOCATIONS:
        assert all("person" not in held.lower() for held in location.holds)
    body = (PKG / "ontology" / "flight-sources.ttl").read_text(encoding="utf-8")
    assert ":Person" not in body
