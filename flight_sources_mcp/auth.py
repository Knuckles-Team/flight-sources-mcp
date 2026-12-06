"""The one place the flight client is declared, from SDK components."""

from scion_sdk.auth.declare import NoAuth, client_factory

from .api_client import Api

# The OpenSky state feed is a public document: the anonymous tier needs no
# outbound authentication. Auth scheme, TLS profile, delegation, retries and
# credential rotation are SDK components.
_http = client_factory(
    url_env="FLIGHT_SOURCES_BASE_URL",
    auth=NoAuth(),
    tls="flight-sources",
    delegation=False,
)


def get_client() -> Api:
    """Return the flight client over the SDK-governed HTTP client."""
    return Api(_http())
