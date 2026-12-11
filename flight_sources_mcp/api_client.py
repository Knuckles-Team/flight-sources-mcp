"""The OpenSky flight-state operations. The SDK serves one MCP tool per public method.

The OpenSky Network state feed (opensky-network.org/api/states/all) reports
the positions of currently airborne aircraft: one public document operation,
optionally bounded by a bounding box and a time window. The feed is a public
document — read-only, no authentication for the anonymous tier, no write
path. The connector normalizes each state row into one fix record with a
deterministic identity (``fix_id`` = registration + report time), so the
declared source maps each row onto the medulla geospatial-v1 :Fix class
through its `ontology_class` hint (CONN-FLIGHT-SOURCES-MCP-R002); the
connector never redeclares a domain class.
"""

from __future__ import annotations

from typing import Any

from scion_sdk.exceptions import RefusalError

# The OpenSky state row layout (the documented column order of the states
# array): registration, callsign, origin country, position time, last contact
# time, longitude, latitude, barometric altitude, ground flag, velocity,
# true track, vertical rate, sensors, geometric altitude.
_icao24, _callsign, _origin, _time_position, _last_contact = 0, 1, 2, 3, 4
_longitude, _latitude, _baro_altitude, _on_ground = 5, 6, 7, 8
_velocity, _true_track, _vertical_rate, _geo_altitude = 9, 10, 11, 13

STATES_PATH = "/api/states/all"


def _fix_id(row: list[Any], sweep_time: Any) -> str:
    """The deterministic fix identity: registration plus the report time.

    The report time is the position time the source states, falling back to
    the last contact and then to the sweep time — one identity per
    registration per report, never per arrival.
    """

    registration = row[_icao24]
    reported = row[_time_position] or row[_last_contact] or sweep_time
    return f"{registration}:{reported}"


def _state_record(row: list[Any], sweep_time: Any) -> dict[str, Any]:
    """One OpenSky state row as one fix record of an aircraft."""

    reported = row[_time_position] or row[_last_contact] or sweep_time
    return {
        "fix_id": _fix_id(row, sweep_time),
        "icao24": row[_icao24],
        "callsign": row[_callsign],
        "origin_country": row[_origin],
        "longitude": row[_longitude],
        "latitude": row[_latitude],
        "baro_altitude_metres": row[_baro_altitude],
        "geo_altitude_metres": row[_geo_altitude],
        "on_ground": row[_on_ground],
        "velocity_metres_per_second": row[_velocity],
        "true_track_degrees": row[_true_track],
        "vertical_rate_metres_per_second": row[_vertical_rate],
        "time": reported,
    }


class Api:
    """One method per OpenSky state-feed API operation."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def get_states(
        self,
        lamin: float | None = None,
        lomin: float | None = None,
        lamax: float | None = None,
        lomax: float | None = None,
        begin: int | None = None,
        end: int | None = None,
    ) -> dict[str, Any]:
        """GET /api/states/all: read the OpenSky state feed, optionally bounded.

        The bounding box is given by all four corners or not at all — a
        partial or out-of-range box refuses. `begin`/`end` are the optional
        epoch-second window. Read-only: the feed is a public document.
        """

        corners = {"lamin": lamin, "lomin": lomin, "lamax": lamax, "lomax": lomax}
        given = {name: value for name, value in corners.items() if value is not None}
        if given and len(given) != 4:
            raise RefusalError(
                "PARTIAL_BOX",
                "a bounding box needs all four corners (lamin, lomin, lamax, lomax)",
            )
        if given:
            for name, value in given.items():
                low, high = (
                    (-90.0, 90.0) if name in ("lamin", "lamax") else (-180.0, 180.0)
                )
                if not low <= value <= high:
                    raise RefusalError(
                        "OUT_OF_RANGE_CORNER",
                        f"{name} {value} is outside [{low:g}, {high:g}]",
                    )
            if given["lamin"] > given["lamax"] or given["lomin"] > given["lomax"]:
                raise RefusalError(
                    "INVERTED_BOX",
                    "the bounding box min corner must not exceed its max corner",
                )
        query = {**given, "begin": begin, "end": end}
        query = {name: value for name, value in query.items() if value is not None}
        document = self._http.get(STATES_PATH, params=query).json()
        sweep_time = document.get("time")
        return {
            "time": sweep_time,
            "states": [
                _state_record(row, sweep_time) for row in document.get("states") or ()
            ],
        }
