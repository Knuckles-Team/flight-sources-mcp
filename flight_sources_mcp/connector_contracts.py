"""What the flight surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
The location holds the medulla geospatial-v1 class the stream maps onto
(:Fix, MEDULLA-GEOSPATIAL-R001; the mapping contract's rule 1 "positions are
fixes"); the connector's own ontology declares only its sync-lifecycle
bookkeeping (CONN-FLIGHT-SOURCES-MCP-R003).
"""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

CONTRACTS = (
    ToolUseContract(
        "read-flight-states",
        (
            ToolStep(
                "flight_sources_get_states",
                params=("lamin", "lomin", "lamax", "lomax", "begin", "end"),
                result=("time", "states"),
                refusals=(
                    Refusal(
                        "PARTIAL_BOX",
                        "a bounding box needs all four corners or none at all",
                    ),
                    Refusal(
                        "OUT_OF_RANGE_CORNER",
                        "a corner is outside its latitude or longitude range",
                    ),
                    Refusal(
                        "INVERTED_BOX",
                        "the bounding box min corner exceeds its max corner",
                    ),
                ),
            ),
        ),
    ),
)
LINKS = (
    SurfaceLink(
        "read-flight-states",
        tools=("flight_sources_get_states",),
        prompts=("flight-sources-operator", "flight-sources-steward"),
        skills=("flight-sources-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "flight_opensky_states",
        ("Fix",),
        "FLIGHT_SOURCES_BASE_URL",
        "flight_sources_get_states",
        federation_key="fix_id",
    ),
)
ROLES = (BusinessRole("steward", tasks=("read-flight-states",)),)
