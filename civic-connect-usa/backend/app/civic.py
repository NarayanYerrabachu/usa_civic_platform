"""Live civic-data integration point (optional).

The app ships with seeded sample data so it runs offline. To use real data,
implement `live_lookup(zip_code)` here and call it from the /api/lookup route
instead of the database lookup. Suggested sources:

  Federal legislators (free, no key):
    https://github.com/unitedstates/congress-legislators
    (current legislators YAML/JSON keyed by state + district)

  ZIP -> congressional district (free):
    https://github.com/OpenSourceActivismTech/us-zipcodes-congress

  State legislators (free key):
    Open States v3 API -> https://v3.openstates.org/  (set OPENSTATES_API_KEY)

  Voting records:
    Congress.gov API -> https://api.congress.gov/  (set CONGRESS_GOV_API_KEY)

Returning None makes the route fall back to seeded DB data.
"""
import os
import httpx

OPENSTATES_API_KEY = os.getenv("OPENSTATES_API_KEY", "")


async def live_lookup(zip_code: str):
    """Return a dict matching LookupResult, or None to use seeded data."""
    if not OPENSTATES_API_KEY:
        return None
    # Example skeleton — extend with real mapping logic for production.
    # async with httpx.AsyncClient(timeout=20) as client:
    #     ...
    return None
