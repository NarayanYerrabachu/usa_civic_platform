"""Seed the database with civic data.

Fetches real US congressional data from the unitedstates/congress-legislators
public dataset. Falls back to fictional sample data if the network is unavailable.
"""
import httpx
from .database import Base, engine, SessionLocal
from . import models

LEGISLATORS_URL = "https://unitedstates.github.io/congress-legislators/legislators-current.json"

ALL_STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
    "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho",
    "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
    "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
    "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah",
    "VT": "Vermont", "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
    "WI": "Wisconsin", "WY": "Wyoming",
}

ZIP_DATA = [
    ("10001", "New York", "NY", "New York", "NY-12", "SD-27", "AD-75"),
    ("90012", "Los Angeles", "CA", "California", "CA-34", "SD-24", "AD-52"),
    ("60601", "Chicago", "IL", "Illinois", "IL-07", "SD-13", "HD-26"),
    ("78701", "Austin", "TX", "Texas", "TX-37", "SD-14", "HD-49"),
    ("02108", "Boston", "MA", "Massachusetts", "MA-08", "SD-2", "HD-8"),
]

# Fictional state-level legislators for all 50 states
# Party reflects approximate real-world state legislative control
STATE_LEGISLATORS = {
    "AL": (("Robert Shelton",    "Republican"), ("Patricia Mays",    "Republican")),
    "AK": (("James Nakamura",    "Republican"), ("Sara Begich",       "Democratic")),
    "AZ": (("Carlos Rivera",     "Republican"), ("Linda Hoffman",     "Democratic")),
    "AR": (("Dale Huckaby",      "Republican"), ("Connie Wright",     "Republican")),
    "CA": (("Victor Aguilar",    "Democratic"), ("Mei-Ling Chen",     "Democratic")),
    "CO": (("Sofia Montoya",     "Democratic"), ("Brian Kowalski",    "Democratic")),
    "CT": (("Evelyn Russo",      "Democratic"), ("Marcus Webb",       "Democratic")),
    "DE": (("Anne Carper",       "Democratic"), ("Tyrone Bowers",     "Democratic")),
    "FL": (("Douglas Hartley",   "Republican"), ("Sandra Espinoza",   "Republican")),
    "GA": (("Marcus Tatum",      "Republican"), ("Keisha Hollis",     "Democratic")),
    "HI": (("Leilani Kahananui", "Democratic"), ("Kenji Matsuda",     "Democratic")),
    "ID": (("Craig Sorenson",    "Republican"), ("Beth Larkin",       "Republican")),
    "IL": (("Margaret Olsen",    "Democratic"), ("Frank DeLuca",      "Democratic")),
    "IN": (("Todd Brinkmann",    "Republican"), ("Angela Porter",     "Republican")),
    "IA": (("Steve Lundgren",    "Republican"), ("Nancy Hoffman",     "Republican")),
    "KS": (("Randy Swanson",     "Republican"), ("Carol Pittman",     "Republican")),
    "KY": (("Billy Combs",       "Republican"), ("Donna Hatfield",    "Republican")),
    "LA": (("Pierre Thibodaux",  "Republican"), ("Monique Arceneaux", "Democratic")),
    "ME": (("Kathleen Bouchard", "Democratic"), ("Peter Arsenault",   "Democratic")),
    "MD": (("Denise Okafor",     "Democratic"), ("Terrance Simms",    "Democratic")),
    "MA": (("Joanna Petrakis",   "Democratic"), ("Liam O'Sullivan",   "Democratic")),
    "MI": (("Rachel Kowalczyk",  "Democratic"), ("Antoine Williams",  "Democratic")),
    "MN": (("Ingrid Larson",     "Democratic"), ("Omar Hassan",       "Democratic")),
    "MS": (("Earl Pittman",      "Republican"), ("Gloria Watkins",    "Republican")),
    "MO": (("Wayne Blunt",       "Republican"), ("Cheryl Garrison",   "Republican")),
    "MT": (("Clint Hargrove",    "Republican"), ("Abigail Sorenson",  "Republican")),
    "NE": (("Darrell Kavan",     "Republican"), ("Tina Gottschalk",   "Republican")),
    "NV": (("Rosa Gutierrez",    "Democratic"), ("Marcus Bell",       "Democratic")),
    "NH": (("Timothy Prescott",  "Republican"), ("Ellen Chadwick",    "Democratic")),
    "NJ": (("Anthony Ferrara",   "Democratic"), ("Yolanda Cruz",      "Democratic")),
    "NM": (("Isabel Sandoval",   "Democratic"), ("Roy Tafoya",        "Democratic")),
    "NY": (("Priya Ramaswamy",   "Democratic"), ("Darnell Brooks",    "Democratic")),
    "NC": (("William Garner",    "Republican"), ("Tonya Freeman",     "Democratic")),
    "ND": (("Kurt Steinberg",    "Republican"), ("Wendy Olafson",     "Republican")),
    "OH": (("Dennis Calhoun",    "Republican"), ("Brenda Norris",     "Democratic")),
    "OK": (("Hank Thurston",     "Republican"), ("Debra Moody",       "Republican")),
    "OR": (("Claire Nakashima",  "Democratic"), ("Jesse Morales",     "Democratic")),
    "PA": (("Frank Kowalski",    "Republican"), ("Diane Rubenstein",  "Democratic")),
    "RI": (("Dominic Ferrante",  "Democratic"), ("Alicia Souza",      "Democratic")),
    "SC": (("Thomas Beaumont",   "Republican"), ("Latoya Simmons",    "Republican")),
    "SD": (("Dale Brandt",       "Republican"), ("Yvonne Lundgren",   "Republican")),
    "TN": (("Bobby Harwell",     "Republican"), ("Tammy Bowman",      "Republican")),
    "TX": (("Wyatt Coleman",     "Republican"), ("Hannah Whitmore",   "Republican")),
    "UT": (("Spencer Kimball",   "Republican"), ("Heather Ashby",     "Republican")),
    "VT": (("Eleanor Girard",    "Democratic"), ("Paul Fontaine",     "Democratic")),
    "VA": (("Carlos Mendez",     "Democratic"), ("Sharon Blackwell",  "Democratic")),
    "WA": (("Keiko Tanaka",      "Democratic"), ("Jerome Okonkwo",    "Democratic")),
    "WV": (("Hank McBride",      "Republican"), ("Donna Skinner",     "Republican")),
    "WI": (("Paul Brauer",       "Republican"), ("Christine Novak",   "Democratic")),
    "WY": (("Brent Caldwell",    "Republican"), ("Susan Haines",      "Republican")),
}

SAMPLE_COMMITTEES = {
    "US Senate": ["Armed Services", "Finance"],
    "US House":  ["Energy & Commerce", "Judiciary"],
    "State Senate": ["Education", "Health & Human Services"],
    "State House":  ["Transportation", "Ways & Means"],
}

SAMPLE_VOTES = [
    {"bill": "HR 1402 — Community Health Funding Act", "position": "Yes",
     "date": "2025-09-14", "summary": "Expanded funding for rural and community health clinics."},
    {"bill": "S 88 — Infrastructure Resilience Act", "position": "Yes",
     "date": "2025-07-02", "summary": "Grants for bridge repair and flood mitigation."},
    {"bill": "HR 990 — Tax Simplification Act", "position": "No",
     "date": "2025-05-19", "summary": "Restructured brackets and removed several deductions."},
    {"bill": "S 211 — Education Access Act", "position": "Yes",
     "date": "2025-03-08", "summary": "Increased Pell-style grants for public colleges."},
]


def _normalize_party(party: str) -> str:
    p = (party or "").strip()
    if p in ("Democrat", "Democratic"):
        return "Democratic"
    if p == "Republican":
        return "Republican"
    if p == "Independent":
        return "Independent"
    return p or "Independent"


def _photo(bioguide: str) -> str | None:
    if not bioguide:
        return None
    return f"https://bioguide.congress.gov/bioguide/photo/{bioguide[0].upper()}/{bioguide}.jpg"


def _fed_rep(name, party, office, state, district, phone, website, bioguide):
    sname = ALL_STATES.get(state, state)
    return models.Representative(
        name=name, party=_normalize_party(party), level="federal",
        office=office, state=state, state_name=sname, district=district,
        photo_url=_photo(bioguide),
        address=f"{office} Office, {sname}",
        phone=phone or "(202) 555-0100",
        website=website,
        term_end="2027-01-03" if office == "US House" else "2029-01-03",
        committees=SAMPLE_COMMITTEES[office],
        bio=f"{name} serves {sname} in the {office}.",
        voting_record=SAMPLE_VOTES,
    )


def _state_rep(name, party, office, state, district):
    sname = ALL_STATES.get(state, state)
    slug = name.split()[0].lower()
    return models.Representative(
        name=name, party=_normalize_party(party), level="state",
        office=office, state=state, state_name=sname, district=district,
        photo_url=f"https://api.dicebear.com/7.x/initials/svg?seed={name.replace(' ', '%20')}",
        address=f"{office} Office, {sname}",
        phone="(555) 555-0150",
        website=f"https://example.gov/{slug}",
        term_end="2027-01-03",
        committees=SAMPLE_COMMITTEES[office],
        bio=f"{name} represents {sname} as a member of the {office}.",
        voting_record=SAMPLE_VOTES,
    )


def _fetch_legislators():
    try:
        resp = httpx.get(LEGISLATORS_URL, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:
        print(f"Warning: could not fetch legislators ({exc}). Using fallback data.")
        return None


def seed():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for z in ZIP_DATA:
            db.add(models.ZipMapping(
                zip_code=z[0], city=z[1], state=z[2], state_name=z[3],
                house_district=z[4], state_senate_district=z[5], state_house_district=z[6],
            ))

        legislators = _fetch_legislators()

        if legislators:
            senators_by_state: dict[str, list] = {}
            house_members: list[dict] = []

            for leg in legislators:
                terms = leg.get("terms", [])
                if not terms:
                    continue
                latest = terms[-1]
                leg_type = latest.get("type")
                state = latest.get("state", "")

                if leg_type == "sen" and state in ALL_STATES:
                    senators_by_state.setdefault(state, []).append(leg)
                elif leg_type == "rep" and state in ALL_STATES:
                    house_members.append(leg)

            # Store ALL senators → drives map party colors for all 50 states
            for state, legs in senators_by_state.items():
                for leg in legs:
                    latest = leg["terms"][-1]
                    n = leg.get("name", {})
                    name = n.get("official_full") or f"{n.get('first','')} {n.get('last','')}".strip()
                    db.add(_fed_rep(
                        name, latest.get("party", ""), "US Senate", state, None,
                        latest.get("phone"), latest.get("url"),
                        leg.get("id", {}).get("bioguide", ""),
                    ))

            # Store ALL House members for all 435 districts
            for leg in house_members:
                latest = leg["terms"][-1]
                state = latest.get("state", "")
                dist = latest.get("district")
                if dist is None:
                    continue
                district_code = f"{state}-{dist:02d}" if isinstance(dist, int) else f"{state}-{dist}"
                n = leg.get("name", {})
                name = n.get("official_full") or f"{n.get('first','')} {n.get('last','')}".strip()
                db.add(_fed_rep(
                    name, latest.get("party", ""), "US House", state, district_code,
                    latest.get("phone"), latest.get("url"),
                    leg.get("id", {}).get("bioguide", ""),
                ))

            print(f"Fetched {sum(len(v) for v in senators_by_state.values())} senators, "
                  f"{len(house_members)} house members across all states.")
        else:
            # Fallback: fictional federal reps using STATE_LEGISLATORS keys
            for st, ((ssn, ssp), _) in STATE_LEGISLATORS.items():
                db.add(_fed_rep(f"Senator A ({st})", "Republican" if ssp == "Republican" else "Democratic",
                                "US Senate", st, None, None, None, ""))
                db.add(_fed_rep(f"Senator B ({st})", "Republican" if ssp == "Republican" else "Democratic",
                                "US Senate", st, None, None, None, ""))
                db.add(_fed_rep(f"Rep. ({st}-01)", "Democratic", "US House", st, f"{st}-01", None, None, ""))

        # Fictional state legislators for ALL 50 states
        for st, ((ssn, ssp), (shn, shp)) in STATE_LEGISLATORS.items():
            db.add(_state_rep(ssn, ssp, "State Senate", st, "SD-1"))
            db.add(_state_rep(shn, shp, "State House", st, "HD-1"))

        # Election + candidates
        election = models.Election(name="2026 General Election", election_date="2026-11-03", active=True)
        db.add(election)
        db.flush()

        seat1 = models.Seat(election_id=election.id, office="US House", state="NY", district="NY-12")
        db.add(seat1); db.flush()
        db.add_all([
            models.Candidate(seat_id=seat1.id, name="Sofia Marchetti", party="Democratic",
                             incumbent=True,
                             photo_url="https://api.dicebear.com/7.x/initials/svg?seed=Sofia%20Marchetti",
                             website="https://example.gov/marchetti",
                             platform="Healthcare access, housing affordability, and climate resilience.",
                             bio="Two-term incumbent focused on local infrastructure and small business."),
            models.Candidate(seat_id=seat1.id, name="Jonathan Pierce", party="Republican",
                             incumbent=False,
                             photo_url="https://api.dicebear.com/7.x/initials/svg?seed=Jonathan%20Pierce",
                             website="https://example.org/pierce",
                             platform="Tax relief, public safety, and reducing federal spending.",
                             bio="Challenger and former city council member running on a fiscal platform."),
            models.Candidate(seat_id=seat1.id, name="Aisha Bello", party="Independent",
                             incumbent=False,
                             photo_url="https://api.dicebear.com/7.x/initials/svg?seed=Aisha%20Bello",
                             website="https://example.net/bello",
                             platform="Government transparency, ranked-choice voting, and ethics reform.",
                             bio="Independent challenger and civic organizer."),
        ])

        seat2 = models.Seat(election_id=election.id, office="US Senate", state="TX", district=None)
        db.add(seat2); db.flush()
        db.add_all([
            models.Candidate(seat_id=seat2.id, name="Gregory Vance", party="Republican",
                             incumbent=True,
                             photo_url="https://api.dicebear.com/7.x/initials/svg?seed=Gregory%20Vance",
                             website="https://example.org/vance",
                             platform="Border security, energy independence, and tax cuts.",
                             bio="Incumbent senator seeking a second term."),
            models.Candidate(seat_id=seat2.id, name="Maria Delgado", party="Democratic",
                             incumbent=False,
                             photo_url="https://api.dicebear.com/7.x/initials/svg?seed=Maria%20Delgado",
                             website="https://example.gov/delgado",
                             platform="Healthcare expansion, public education funding, and clean energy jobs.",
                             bio="Challenger, state representative and former teacher."),
        ])

        db.commit()
        print("Seeded civic data successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
