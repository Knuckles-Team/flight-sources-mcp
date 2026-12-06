"""Declared data sources: typed data the SDK reads with `load_declaration`.

The flight stream maps onto the medulla geospatial-v1 vocabulary: one state
row becomes one :Fix (MEDULLA-GEOSPATIAL-R001; the mapping contract's rule 1
"positions are fixes") through the `ontology_class` hint, never by
re-declaring the class here. Consecutive fixes of one asset join its :Track
engine-side through :hasFix/:fixSequence — the connector holds no track code.
The deterministic fix identity (registration plus the report time the source
states) keeps one identity per registration per report, never per arrival.
Bounded sweeps and durable receipts are the SDK source lifecycle
(SCION-SOURCE-INGEST-R001); the retention window for this high-cadence feed
is a governed engine fact (MEDULLA-GEOSPATIAL-R005). The OpenSky dataset's
licence terms (non-commercial research and education) ride the evidence
spine per the mapping contract's rule 5.
See CONN-FLIGHT-SOURCES-MCP-R002 and the binding contracts: medulla
specs/geospatial-world-model/contracts/connector-geospatial-mapping.md and
scion-sdk specs/scion-source-ingest/contracts/geospatial-live-feed.md.
"""

from scion_sdk.ingest.live_declaration import source_meta

SCHEMA_VERSION = 1

SOURCES = (
    source_meta(
        tool="flight_sources_get_states",
        source_id="flight_opensky_states",
        record_type="Fix",
        records_path="states",
        id_field="fix_id",
        title_field="callsign",
        ontology_class="Fix",
        fields={
            "geoLatitude": "latitude",
            "geoLongitude": "longitude",
            "observedAt": "time",
            "geoAltitudeMetres": "geo_altitude_metres",
            "courseOverGround": "true_track_degrees",
            "speedOverGround": "velocity_metres_per_second",
        },
    ),
)
