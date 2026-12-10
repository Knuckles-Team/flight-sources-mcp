---
name: flight-sources-operations
skill_type: skill
domain: connector
description: >-
  Read the OpenSky flight-state feed through the connector's MCP tools. Use
  when answering questions about live aircraft positions, registrations,
  callsigns, altitudes or feed recency.
---

# Flight Sources operations

1. Read the state feed with `flight_sources_get_states`, optionally bounded
   by a bounding box (all four corners or none) and an epoch-second window.
2. Report fixes with their registration (icao24), callsign, position,
   altitude and the sweep time. Never invent a position the feed does not
   report.
3. ADS-B is a public broadcast: it may be incomplete, delayed, spoofed or
   decoded in error. Report positions as reported; never present them as
   navigation truth.
4. The feed models aircraft positions, never people: no answer names a
   natural person as a subject of the data.
