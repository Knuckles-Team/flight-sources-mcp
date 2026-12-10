"""MCP connector for the OpenSky flight-state feed."""

from scion_sdk.connector import Connector

from .api_client import Api
from .auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions=(
        "Operate the OpenSky flight-state feed. Read the state snapshot; "
        "ADS-B is a public broadcast that may be incomplete, delayed or "
        "spoofed — report positions as reported, never as navigation truth."
    ),
)
