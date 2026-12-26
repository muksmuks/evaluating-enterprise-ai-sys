#!/usr/bin/env python3
"""Plan the Kestrelmark dataset: every fact, person, date and question.

The planner is deterministic (fixed seed) and calls no language model.
It writes:
  kestrelmark/structured/*.csv   the tables, final as written here
  build/plan.json                one brief per text artifact, for write.py
  questions.jsonl                the questions and their ground truth

write.py then asks a language model to write each text artifact, and must
keep every string in the brief's `must_include` list word for word. Each
answer is one of those strings, an artifact's id or a value in the tables
written here, so the answer key stays true to the text.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import random
import re
import sys

from common import BUILD, COMPANY, DOMAIN, OUT, PLAN, QUESTIONS, write_csv

SEED = 2027
rng = random.Random(SEED)
START, END = dt.date(2025, 1, 6), dt.date(2026, 12, 18)
TD = dt.timedelta


def d(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def rand_date(a: dt.date, b: dt.date) -> dt.date:
    return a + TD(days=rng.randint(0, max(0, (b - a).days)))


def workday(x: dt.date) -> dt.date:
    while x.weekday() >= 5:
        x += TD(days=1)
    return x


def human(x: dt.date) -> str:
    return f"{x.day} {x.strftime('%B')} {x.year}"


def money(n: int) -> str:
    return f"USD {n:,}"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


# ---------------------------------------------------------------- people
FIRST = ["Aarav", "Ananya", "Rohan", "Priya", "Vikram", "Meera", "Arjun", "Kavya",
         "Ishaan", "Diya", "Kabir", "Nisha", "Siddharth", "Tara", "Aditya", "Leela",
         "Farhan", "Zoya", "Rahul", "Sneha", "Oliver", "Amelia", "Harry", "Isla",
         "George", "Freya", "Jack", "Grace", "Noah", "Ava", "Liam", "Mia", "Ethan",
         "Chloe", "Lucas", "Sofia", "Mateo", "Valentina", "Diego", "Camila", "Kenji",
         "Yuki", "Hiroshi", "Aiko", "Wei", "Lin", "Jun", "Mei", "Chinedu", "Amara",
         "Kwame", "Zainab", "Tunde", "Ifeoma", "Omar", "Layla", "Yusuf", "Hana",
         "Elif", "Emre", "Lars", "Ingrid", "Sven", "Astrid", "Pierre", "Camille",
         "Luca", "Giulia", "Marek", "Zofia"]
LAST = ["Sharma", "Iyer", "Nair", "Reddy", "Kulkarni", "Banerjee", "Menon",
        "Chatterjee", "Deshpande", "Rao", "Gupta", "Joshi", "Mehta", "Pillai", "Bose",
        "Thompson", "Clarke", "Hughes", "Patel", "Walsh", "Fraser", "Doyle", "Okafor",
        "Mensah", "Adeyemi", "Haddad", "Rahman", "Khan", "Siddiqui", "Tanaka", "Sato",
        "Nakamura", "Chen", "Wang", "Liu", "Zhang", "Kim", "Park", "Nguyen", "Tran",
        "Santos", "Ferreira", "Alvarez", "Romero", "Moreno", "Rossi", "Bianchi",
        "Novak", "Kowalski", "Lindqvist", "Berg", "Larsen", "Dubois", "Moreau",
        "Schmidt", "Weber", "Fischer", "Yilmaz", "Demir", "Costa", "Silva", "Murphy",
        "Byrne", "Kelly", "Evans", "Morgan", "Hayes", "Brennan", "Quinn", "Sinclair"]
used_names: set[str] = set()
used_first: set[str] = set()


def new_name() -> str:
    # Unique first names keep people distinguishable in chat and transcripts.
    while True:
        f, l = rng.choice(FIRST), rng.choice(LAST)
        if f not in used_first:
            used_first.add(f)
            used_names.add(f"{f} {l}")
            return f"{f} {l}"


def other_name() -> str:
    """A name for an outsider (customer contact or a person who does not exist)."""
    while True:
        n = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        if n not in used_names and n.split()[0] not in used_first:
            used_names.add(n)
            return n


OFFICES = ["Bengaluru", "Pune", "London", "Austin", "Singapore"]
employees: list[dict] = []


def add_emp(title, team, manager, office=None, new_joiner_ok=True):
    name = new_name()
    if new_joiner_ok and rng.random() < 0.16:
        start = workday(rand_date(d("2025-02-03"), d("2026-10-30")))
    else:
        start = rand_date(d("2019-03-01"), d("2024-11-29"))
    first, last = name.split(" ", 1)
    e = dict(employee_id=f"E{len(employees) + 1:03d}", name=name, title=title,
             team=team, office=office or rng.choice(OFFICES),
             manager_id=manager["employee_id"] if manager else "",
             start_date=start.isoformat(),
             email=f"{first.lower()}.{last.lower()}@{DOMAIN}")
    employees.append(e)
    return e


def started(e, when: dt.date) -> bool:
    return d(e["start_date"]) <= when


ceo = add_emp("Chief Executive Officer", "Leadership", None, "Bengaluru", False)
cto = add_emp("Chief Technology Officer", "Leadership", ceo, "Bengaluru", False)
vpe = add_emp("VP Engineering", "Leadership", cto, "Pune", False)
vps = add_emp("VP Sales", "Leadership", ceo, "London", False)
hcs = add_emp("Head of Customer Success", "Customer Success", ceo, "London", False)
hsup = add_emp("Head of Support", "Support", cto, "Bengaluru", False)
hpeople = add_emp("Head of People", "People", ceo, "Bengaluru", False)
cfo = add_emp("Chief Financial Officer", "Finance", ceo, "London", False)
counsel = add_emp("General Counsel", "Legal", ceo, "London", False)

PRODUCTS = [
    dict(key="lumen", name="Lumen Query", repo="lumen-query",
         what="lets business users ask questions of their data warehouse in plain language and returns answers with the SQL it ran",
         versions=["2.4", "3.0", "3.1", "3.2", "4.0"], fake_versions=["3.7", "1.9", "5.1"],
         settings=[("Default query timeout", ["30 seconds", "60 seconds", "90 seconds", "120 seconds"]),
                   ("Maximum result rows", ["10,000 rows", "50,000 rows", "100,000 rows", "250,000 rows"]),
                   ("Query history retention", ["30 days", "90 days", "180 days", "365 days"])],
         modules=["sql planner", "dialect layer", "answer composer", "conversation store", "result cache", "connectors", "web app"],
         features=["query history search", "semantic layer support", "answers in team chat",
                   "an SQL explanation panel", "fiscal calendar support", "query cost estimates",
                   "saved questions", "admin usage reports"]),
    dict(key="driftwood", name="Driftwood Catalogue", repo="driftwood-catalogue",
         what="is a data catalogue that tracks datasets, owners, lineage, glossary terms and access requests",
         versions=["1.6", "1.7", "2.0", "2.1", "2.2"], fake_versions=["2.6", "1.2", "3.0"],
         settings=[("Metadata sync interval", ["1 hour", "6 hours", "12 hours", "24 hours"]),
                   ("Maximum lineage depth", ["3 levels", "5 levels", "8 levels", "10 levels"]),
                   ("Audit log retention", ["90 days", "180 days", "365 days", "730 days"])],
         modules=["lineage parser", "metadata sync", "search index", "glossary", "access requests", "tagging", "web app"],
         features=["column-level lineage", "data contracts", "glossary approvals",
                   "automatic tagging of personal data", "dataset popularity ranking",
                   "Apache Iceberg support", "weekly owner digests", "a self-service access request workflow"]),
    dict(key="beacon", name="Beacon Insights", repo="beacon-insights",
         what="builds dashboards, scheduled reports and metric alerts on top of company data",
         versions=["5.2", "5.3", "6.0", "6.1", "6.2"], fake_versions=["5.8", "4.1", "7.0"],
         settings=[("Minimum alert interval", ["1 minute", "5 minutes", "15 minutes", "30 minutes"]),
                   ("Maximum tiles per dashboard", ["24 tiles", "40 tiles", "60 tiles", "80 tiles"]),
                   ("Report archive retention", ["30 days", "90 days", "180 days", "365 days"])],
         modules=["alert worker", "scheduler", "report renderer", "embed SDK", "tile engine", "sharing", "web app"],
         features=["anomaly alerts", "embedded dashboards", "scheduled PDF reports",
                   "a mobile layout", "dashboard version history", "natural-language summaries",
                   "alert snoozing", "custom colour themes"]),
]
FAKE_PRODUCTS = ["Lumen Stream", "Driftwood Vault", "Beacon Pulse", "Kestrel Forecast",
                 "Lumen Notebooks", "Harbour Sync", "Beacon Studio", "Driftwood Guard"]
CONNECTORS = ["PostgreSQL", "MySQL", "DuckDB", "SQLite", "Parquet files", "CSV files",
              "Apache Iceberg", "REST APIs"]

team: dict[str, dict] = {}
for p in PRODUCTS:
    em = add_emp("Engineering Manager", p["name"], vpe, new_joiner_ok=False)
    pm = add_emp("Product Manager", p["name"], cto, new_joiner_ok=False)
    designer = add_emp("Product Designer", p["name"], pm)
    engs = [add_emp(rng.choice(["Software Engineer", "Senior Software Engineer",
                                "Senior Software Engineer", "Staff Engineer"]),
                    p["name"], em, new_joiner_ok=(i > 2)) for i in range(6)]
    team[p["key"]] = dict(em=em, pm=pm, designer=designer, engs=engs)
plat_em = add_emp("Engineering Manager", "Platform", vpe, "Pune", False)
plat_engs = [add_emp(t, "Platform", plat_em, new_joiner_ok=(i > 1)) for i, t in enumerate(
    ["Security Lead", "Site Reliability Engineer", "Site Reliability Engineer", "Software Engineer"])]
aes = [add_emp("Account Executive", "Sales", vps, new_joiner_ok=(i > 3)) for i in range(6)]
ses = [add_emp("Sales Engineer", "Sales", vps) for _ in range(2)]
csms = [add_emp("Customer Success Manager", "Customer Success", hcs, new_joiner_ok=(i > 3)) for i in range(6)]
sups = [add_emp("Support Engineer", "Support", hsup, new_joiner_ok=(i > 3)) for i in range(6)]
add_emp("People Partner", "People", hpeople)
add_emp("Finance Analyst", "Finance", cfo)
add_emp("Finance Analyst", "Finance", cfo)
add_emp("Legal Counsel", "Legal", counsel)
EMP = {e["employee_id"]: e for e in employees}
BY_NAME = {e["name"]: e for e in employees}


def role(e) -> str:
    return f"{e['name']} ({e['title']}, {e['team']})"


# ---------------------------------------------------------------- versions
releases: dict[str, list[dict]] = {}
for p in PRODUCTS:
    t = rand_date(d("2025-01-13"), d("2025-02-21"))
    idx = [rng.randrange(4) for _ in p["settings"]]
    conns = rng.sample(CONNECTORS, 3)
    remaining = [c for c in CONNECTORS if c not in conns]
    sso_at = rng.randint(1, 3)
    first_changed = False
    out = []
    for vi, v in enumerate(p["versions"]):
        if vi:
            t = workday(t + TD(days=rng.randint(120, 150)))
        t = workday(t)
        changes, added = [], []
        if vi:
            for si, (label, vals) in enumerate(p["settings"]):
                force = si == 0 and vi == 3 and not first_changed
                if rng.random() < 0.4 or force:
                    new = rng.choice([k for k in range(4) if k != idx[si]])
                    changes.append((label, vals[idx[si]], vals[new]))
                    idx[si] = new
                    first_changed |= si == 0
            if remaining and rng.random() < 0.6:
                c = remaining.pop(rng.randrange(len(remaining)))
                conns = conns + [c]
                added.append(c)
        out.append(dict(version=v, date=t,
                        settings={lab: vals[idx[si]] for si, (lab, vals) in enumerate(p["settings"])},
                        connectors=list(conns), sso=vi >= sso_at, sso_new=vi == sso_at,
                        changes=changes, added=added, features=[], fixes=[]))
    releases[p["key"]] = out
PRODUCT_BY_KEY = {p["key"]: p for p in PRODUCTS}


def release_after(pkey, when):
    for r in releases[pkey]:
        if r["date"] > when:
            return r
    return None


# ---------------------------------------------------------------- customers
PREFIXES = ["Harbourline", "Ferncastle", "Brightwater", "Copperleaf", "Northgate",
            "Silverbirch", "Redkite", "Bluestone", "Oakridge", "Marigold", "Kingfisher",
            "Stonebridge", "Ashgrove", "Sunfield", "Cloudberry", "Ironwood", "Larkspur",
            "Westmere", "Seabright", "Amberfield", "Willowmere", "Highmoor", "Clearbrook",
            "Foxglove", "Thornbury", "Meadowlark", "Pinecrest", "Starling", "Hollybank",
            "Elmstead", "Juniper", "Saltmarsh", "Rosehill", "Lindenwood", "Brackenridge",
            "Quayside", "Greyfriars", "Mistral", "Tanglewood", "Coldharbour",
            # spares, used only for customers that do not exist
            "Blackthorn", "Fairhaven", "Goldcrest", "Hazelmere", "Kittiwake", "Lowmoor",
            "Nettlebed", "Ravensworth", "Swallowfield", "Wrenfield"]
INDUSTRIES = {"Healthcare": ["Health", "Diagnostics"], "Retail": ["Retail", "Stores"],
              "Financial services": ["Capital", "Insurance"], "Logistics": ["Logistics", "Freight"],
              "Manufacturing": ["Industries", "Manufacturing"], "Energy": ["Energy", "Power"],
              "Education": ["Learning", "Academy"], "Telecoms": ["Telecom", "Networks"]}
REGIONS = ["India", "UK and Ireland", "North America", "South-East Asia", "Europe"]
CONTACT_ROLES = ["Head of Data", "Analytics Lead", "Chief Technology Officer",
                 "Data Platform Manager", "Director of Business Intelligence"]
customers: list[dict] = []
for i, prefix in enumerate(PREFIXES[:40]):
    ind = rng.choice(list(INDUSTRIES))
    plan = rng.choices(["Starter", "Growth", "Enterprise"], [10, 16, 14])[0]
    n_prod = {"Starter": 1, "Growth": rng.randint(1, 2), "Enterprise": rng.randint(2, 3)}[plan]
    prods = sorted(rng.sample([p["name"] for p in PRODUCTS], n_prod))
    arr = {"Starter": rng.randint(12, 40), "Growth": rng.randint(40, 150),
           "Enterprise": rng.randint(150, 900)}[plan] * 1000
    signed = rand_date(d("2021-01-04"), d("2026-06-30"))
    renew = ""
    if rng.random() < 0.7:
        r = signed.replace(year=2027) if not (signed.month == 2 and signed.day == 29) else d("2027-03-01")
        renew = r.isoformat()
    ae, csm = rng.choice(aes[:4]), rng.choice(csms[:4])
    customers.append(dict(
        customer_id=f"C{i + 1:03d}", name=f"{prefix} {rng.choice(INDUSTRIES[ind])}", industry=ind,
        region=rng.choice(REGIONS), plan=plan, products="; ".join(prods), arr_usd=arr,
        signed_date=signed.isoformat(), renewal_date=renew,
        account_executive=ae["name"], account_executive_id=ae["employee_id"],
        customer_success_manager=csm["name"], csm_id=csm["employee_id"],
        main_contact=other_name(), main_contact_role=rng.choice(CONTACT_ROLES)))
CUST = {c["customer_id"]: c for c in customers}
FAKE_CUSTOMERS = [f"{p} {rng.choice(sum(INDUSTRIES.values(), []))}" for p in PREFIXES[40:]]
FAKE_PEOPLE = [other_name() for _ in range(22)]


def uses(c, pname):
    return pname in c["products"].split("; ")


# ---------------------------------------------------------------- bugs and storylines
# (PR title, what goes wrong, workaround, root cause)
BUGS = {
 "lumen": [
  ("Use the fiscal calendar for relative date filters", "date filters such as 'last quarter' use the calendar year instead of the fiscal year", "state the date range explicitly, for example 'between 1 April and 30 June'", "the date parser ignored the workspace's fiscal-year setting"),
  ("Push filters below joins in the SQL planner", "questions that join more than five tables time out", "split the question into two smaller questions", "the planner generated a cross join before applying filters"),
  ("Quote identifiers that contain spaces", "column names with spaces are returned without quotes, so the generated SQL fails", "create a view that renames the column without spaces", "identifier quoting was skipped for the DuckDB dialect"),
  ("Carry the currency column into answers", "answers show amounts in the wrong currency for multi-currency tables", "name the currency in the question, for example 'in euros'", "the currency column was not passed to the answer template"),
  ("Stream full results for CSV downloads", "CSV downloads of a result stop at 10,000 rows", "use the export API, which streams every row", "the download used the preview buffer instead of the full result"),
  ("Keep filters across follow-up questions", "follow-up questions lose the filters from the previous question", "repeat the filters in the follow-up question", "the conversation state was reset whenever a cached result was served"),
  ("Include permissions in the result cache key", "row-level permissions are not applied to cached results", "turn off result caching for workspaces that use row-level permissions", "the cache key did not include the user's permission set"),
  ("Render timestamps in the workspace time zone", "the SQL preview shows timestamps in the wrong time zone", "set the workspace time zone explicitly in the admin settings", "timestamps were formatted in the server's time zone"),
  ("Accept Devanagari input in the language detector", "questions written in Hindi return an empty answer", "ask the question in English until the fix ships", "the language detector rejected Devanagari input"),
  ("Resolve table aliases per query", "the explanation panel cites the wrong source table", "check the generated SQL rather than the explanation", "table aliases were resolved against the previous query"),
 ],
 "driftwood": [
  ("Track history for replaced views", "lineage graphs stop at views created with CREATE OR REPLACE", "re-run the lineage scan after each view change", "the parser treated replaced views as new objects without history"),
  ("Notify owners when a dataset is deprecated", "dataset owners are not notified when a dataset is deprecated", "email the owners directly from the dataset page", "the deprecation event was never published to the notification service"),
  ("Index underscores in column names", "search returns no results for column names containing underscores", "search with spaces instead of underscores", "the tokeniser split on underscores but the index did not"),
  ("Page through large schemas during metadata sync", "the nightly metadata sync skips schemas with more than 2,000 tables", "split the sync into one job per schema", "the sync read only the first page of results from the metadata API"),
  ("Key personal-data tags on column ids", "personal-data tags are lost when a column is renamed", "rename columns through the catalogue so the tags move with them", "tags were keyed on the column name instead of the column id"),
  ("Strip byte-order marks in glossary imports", "the glossary import rejects UTF-8 files that start with a byte-order mark", "save the file without a byte-order mark before importing", "the importer did not strip the byte-order mark"),
  ("Read snapshot times for Iceberg tables", "dataset freshness shows 'unknown' for Apache Iceberg tables", "add a manual freshness check job for those tables", "the Iceberg snapshot timestamp was never read"),
  ("Refresh approvers when ownership changes", "access requests are sent to former dataset owners", "update the owner in the dataset settings before anyone requests access", "the approver list was cached for 30 days"),
  ("Export column-level edges in lineage JSON", "the lineage JSON export drops column-level edges", "use the lineage API instead of the JSON export", "the exporter serialised only table-level edges"),
  ("Make dataset ids independent of connectors", "duplicate datasets appear after a connector is removed and added again", "delete the old connector's datasets before adding the connector again", "dataset ids included the connector id"),
 ],
 "beacon": [
  ("Store schedules in UTC with an offset", "scheduled dashboard emails arrive an hour late after a daylight-saving change", "schedule the email in UTC", "the scheduler stored local times without an offset"),
  ("Deduplicate alerts by field", "metric alerts fire twice when a dashboard has two filters on the same field", "combine the two filters into one", "the alert evaluator deduplicated by filter id instead of by field"),
  ("Measure page width after fonts load", "PDF exports cut off the last column of wide tables", "switch the export to landscape", "the page width was computed before the fonts had loaded"),
  ("Guard percentage change against empty periods", "the percentage-change tile shows an error when the previous period has no data", "set a minimum baseline in the tile settings", "there was no guard for an empty comparison period"),
  ("Respect the viewer's locale in embedded dashboards", "embedded dashboards ignore the viewer's locale for number formats", "pass the locale as a URL parameter", "the embed SDK did not read the browser locale"),
  ("Share connections between tiles", "dashboards load slowly when more than 40 tiles use one data source", "split the dashboard into tabs", "each tile opened its own database connection"),
  ("Remove deactivated users from alert lists", "people who have left a customer's company still receive alert emails", "remove them from the alert recipients by hand", "deactivated users were not removed from alert lists"),
  ("Keep the heatmap colour scale fixed", "the heatmap colour scale resets when the date range changes", "fix the scale range in the chart settings", "the scale domain was recalculated for every query"),
  ("Set shared-link expiry in days", "shared links expire after 24 hours instead of 7 days", "create a new link from the share menu when the old one expires", "the expiry was set in hours instead of days"),
  ("Use the light theme for image exports", "dark mode makes axis labels unreadable in exported images", "export from light mode", "exports reused the on-screen theme"),
 ],
}

pr_slots: dict[str, list[dict]] = {p["repo"]: [] for p in PRODUCTS}
pr_slots["kestrel-platform"] = []
storylines: list[dict] = []
for p in PRODUCTS:
    users = [c for c in customers if uses(c, p["name"])]
    s1 = set(rng.sample(range(10), 2))
    for bi, (title, short, workaround, root) in enumerate(BUGS[p["key"]]):
        rel = releases[p["key"]]
        vi = rng.randint(0, 3)
        opened = workday(rand_date(rel[vi]["date"] + TD(days=5), rel[vi + 1]["date"] - TD(days=40)))
        engs = [e for e in team[p["key"]]["engs"] if started(e, opened)]
        fixer = rng.choice(engs)
        reviewer = rng.choice([e for e in engs if e is not fixer])
        merged = workday(rand_date(opened + TD(days=3), min(opened + TD(days=21), rel[vi + 1]["date"] - TD(days=8))))
        created = opened + TD(days=1)
        support = rng.choice([e for e in sups if started(e, opened)])
        cust = rng.choice(users)
        sl = dict(product=p["key"], pname=p["name"], title=title, short=short,
                  workaround=workaround, root=root, opened=opened, merged=merged,
                  version=rel[vi]["version"], fix_version=rel[vi + 1]["version"],
                  severity="S1" if bi in s1 else rng.choice(["S2", "S2", "S3"]),
                  customer=cust, fixer=fixer, reviewer=reviewer, support=support)
        slot = dict(repo=p["repo"], kind="story", story=sl, title=title,
                    author=fixer, reviewers=[reviewer], created=created, merged=merged, state="merged")
        sl["slot"] = slot
        pr_slots[p["repo"]].append(slot)
        rel[vi + 1]["fixes"].append(sl)
        storylines.append(sl)

# filler pull requests: the writer invents a realistic title and body for each
for repo, members, mods in [(p["repo"], team[p["key"]]["engs"] + [team[p["key"]]["em"]], p["modules"]) for p in PRODUCTS] + \
        [("kestrel-platform", plat_engs + [plat_em], ["ci pipeline", "deploy tooling", "secrets", "observability", "base images", "access control"])]:
    for _ in range(50):
        created = workday(rand_date(START, END))
        pool = [e for e in members if started(e, created)]
        author = rng.choice(pool)
        others = [e for e in pool if e is not author]
        state = "open" if created > END - TD(days=21) else rng.choices(["merged", "closed"], [92, 8])[0]
        merged = workday(created + TD(days=rng.randint(0, 6))) if state == "merged" else None
        pr_slots[repo].append(dict(repo=repo, kind="filler", module=rng.choice(mods),
                                   author=author, reviewers=rng.sample(others, rng.randint(1, 2)) if state != "open" else [],
                                   created=created, merged=merged, state=state))
for repo, slots in pr_slots.items():
    slots.sort(key=lambda s: (s["created"], s["author"]["name"]))
    for n, s in enumerate(slots, start=1):
        s["number"] = n
        s["ref"] = f"{repo}#{n}"

# ---------------------------------------------------------------- tickets
FILLER_SUBJECTS = {
    "lumen": ["Answer slower than usual for sales questions", "How to connect a second warehouse",
              "User cannot see a shared question", "Request to raise the query timeout",
              "SQL preview missing for one user", "Question about query history export"],
    "driftwood": ["Owner field shows a former employee", "How to bulk-import glossary terms",
                  "Lineage graph slow for a large schema", "Request for a new tag category",
                  "Search ranking looks wrong", "Access request stuck in pending"],
    "beacon": ["Dashboard tile shows stale numbers", "How to embed a dashboard in an intranet page",
               "Alert email went to spam", "Request for a new chart type",
               "Report schedule missing in the list", "Dashboard permissions question"],
}
tickets = []
for sl in storylines:
    tickets.append(dict(sl=sl, customer=sl["customer"], pkey=sl["product"], version=sl["version"],
                        severity=sl["severity"], opened=sl["opened"], resolved=sl["merged"],
                        assignee=sl["support"], subject=sl["short"][0].upper() + sl["short"][1:]))
for _ in range(170):
    c = rng.choice(customers)
    pname = rng.choice(c["products"].split("; "))
    pkey = next(p["key"] for p in PRODUCTS if p["name"] == pname)
    opened = workday(rand_date(START, END))
    current = [r for r in releases[pkey] if r["date"] <= opened]
    ver = current[-1]["version"] if current else releases[pkey][0]["version"]
    resolved = workday(opened + TD(days=rng.randint(0, 12))) if opened < END - TD(days=20) else None
    tickets.append(dict(sl=None, customer=c, pkey=pkey, version=ver,
                        severity=rng.choices(["S2", "S3", "S4"], [2, 5, 4])[0], opened=opened,
                        resolved=resolved, assignee=rng.choice([e for e in sups if started(e, opened)]),
                        subject=rng.choice(FILLER_SUBJECTS[pkey])))
tickets.sort(key=lambda t: (t["opened"], t["subject"]))
for i, t in enumerate(tickets, start=1):
    t["id"] = f"TKT-{i:04d}"
    if t["sl"]:
        t["sl"]["ticket"] = t["id"]
        t["sl"]["slot"]["ticket"] = t["id"]

# ---------------------------------------------------------------- deals
deals = []
for c in customers:
    for _ in range(rng.randint(1, 4)):
        p = rng.choice(PRODUCTS)
        close = rand_date(START, END)
        stage = rng.choices(["Won", "Lost"], [7, 3])[0] if close < d("2026-10-01") else \
            rng.choice(["Prospecting", "Proposal", "Negotiation"])
        lo, hi = {"Starter": (8, 30), "Growth": (30, 120), "Enterprise": (120, 600)}[c["plan"]]
        deals.append(dict(customer=c, product=p["name"], stage=stage, amount=rng.randint(lo, hi) * 1000,
                          close=close, owner=BY_NAME[c["account_executive"]]))
deals.sort(key=lambda x: (x["close"], x["customer"]["customer_id"]))
for i, x in enumerate(deals, start=1):
    x["id"] = f"D-{i:04d}"

# ---------------------------------------------------------------- artifacts
artifacts: list[dict] = []


def artifact(kind, date, title, brief, must, people, length, meta=None, **extra):
    a = dict(kind=kind, date=date.isoformat(), title=title, brief=brief,
             must_include=list(dict.fromkeys(must)), people=sorted(set(people)),
             length=length, meta=meta or {}, **extra)
    artifacts.append(a)
    return a


COMPANY_BRIEF = (
    f"{COMPANY} is an invented software company of about {len(employees)} people with offices in "
    f"{', '.join(OFFICES[:-1])} and {OFFICES[-1]}. It sells three products: "
    + "; ".join(f"{p['name']}, which {p['what']}" for p in PRODUCTS) + ".")

# --- product syncs with decisions
decisions = []
for p in PRODUCTS:
    tm = team[p["key"]]
    feats = p["features"][:]
    rng.shuffle(feats)
    span = (END - START).days // 8
    for k in range(8):
        date = workday(rand_date(START + TD(days=span * k), START + TD(days=span * (k + 1) - 3)))
        feat = feats[k]
        nxt = release_after(p["key"], date + TD(days=14))
        kind = rng.choices(["ship", "beta", "postpone"], [55, 25, 20])[0]
        if kind == "ship" and not nxt:
            kind = "beta"
        owner = rng.choice([tm["pm"], tm["em"]])
        due = workday(date + TD(days=rng.randint(7, 21)))
        task = rng.choice(["write the rollout plan", "confirm design sign-off",
                           "draft the customer announcement", "estimate the engineering effort"])
        task_full = f"{task} for {feat}"
        dec = dict(product=p["key"], pname=p["name"], feature=feat, kind=kind, date=date,
                   owner=owner, due=due, task=task_full)
        must = [feat, owner["name"], human(due), task_full]
        if kind == "ship":
            dec["version"] = f"{p['name']} {nxt['version']}"
            nxt["features"].append(feat)
            line = f"Decision: {feat} ships in {dec['version']}."
            must += [dec["version"]]
        elif kind == "beta":
            dec["beta_n"] = rng.choice([5, 8, 10, 12, 15, 20])
            line = f"Decision: {feat} goes to a closed beta with {dec['beta_n']} customers before general availability."
            must += [f"{dec['beta_n']} customers"]
        else:
            line = f"Decision: {feat} is postponed; the team will revisit it at the next quarterly planning."
            must += ["postponed"]
        attendees = [tm["pm"], tm["em"]] + rng.sample([e for e in tm["engs"] if started(e, date)], 3) + \
            ([tm["designer"]] if started(tm["designer"], date) else [])
        open_t = [t for t in tickets if t["pkey"] == p["key"] and t["opened"] <= date and
                  (t["resolved"] is None or t["resolved"] > date)]
        dec["artifact"] = artifact(
            "meeting", date, f"{p['name']} product sync",
            f"Transcript of the {p['name']} product sync on {human(date)}. Open with brief status updates "
            f"(engineering progress on the {', '.join(rng.sample(p['modules'], 2))} work; {len(open_t)} support tickets are open). "
            f"Then discuss {feat}: weigh it against reliability work and customer demand. Record the outcome as a line "
            f"starting 'Decision:' that says exactly: \"{line[10:]}\" Then record an action line: "
            f"\"Action: {owner['name']} to {task_full} by {human(due)}.\"",
            must, [e["name"] for e in attendees], "500-700 words",
            meta=dict(type="product_sync", product=p["name"],
                      attendees=[role(e) for e in attendees]))
        decisions.append(dec)

# --- customer QBRs
qbrs = []
for c in [c for c in customers if c["plan"] == "Enterprise"][:10]:
    date = workday(rand_date(d("2025-03-03"), d("2026-11-27")))
    pname = rng.choice(c["products"].split("; "))
    p = next(x for x in PRODUCTS if x["name"] == pname)
    ask = rng.choice(p["features"])
    seats = rng.choice([25, 40, 50, 75, 100, 150, 200])
    csm, ae = BY_NAME[c["customer_success_manager"]], BY_NAME[c["account_executive"]]
    q = dict(customer=c, product=pname, ask=ask, seats=seats, date=date)
    q["artifact"] = artifact(
        "meeting", date, f"{c['name']} quarterly business review",
        f"Transcript of a quarterly business review between {COMPANY} and its customer {c['name']} "
        f"({c['industry']}, {c['region']}). The customer's {c['main_contact_role']}, {c['main_contact']}, attends. "
        f"Cover adoption of {pname}, one or two pain points, and the roadmap. {c['main_contact']} asks for {ask} "
        f"in {pname}. They agree to expand {pname} to {seats} seats from {human(workday(date + TD(days=30)))}.",
        [c["name"], c["main_contact"], ask, f"{seats} seats", pname],
        [csm["name"], ae["name"], c["main_contact"]], "500-700 words",
        meta=dict(type="customer_qbr", customer=c["name"],
                  attendees=[role(csm), role(ae), f"{c['main_contact']} ({c['main_contact_role']}, {c['name']})"]))
    qbrs.append(q)

# --- incident reviews for S1 storylines
for sl in [s for s in storylines if s["severity"] == "S1"]:
    date = workday(sl["merged"] + TD(days=rng.randint(2, 6)))
    tm = team[sl["product"]]
    sl["affected"] = rng.randint(3, 14)
    sl["impact_days"] = (sl["merged"] - sl["opened"]).days
    att = [tm["em"], sl["fixer"], sl["support"], hsup]
    sl["review"] = artifact(
        "meeting", date, f"Incident review: {sl['title']}",
        f"Blameless incident review for an S1 issue in {sl['pname']} {sl['version']}: {sl['short']}. "
        f"It was reported in ticket {sl['ticket']}. Root cause: {sl['root']}. "
        f"{sl['affected']} customers were affected. The fix is {sl['slot']['ref']}, shipping in "
        f"{sl['pname']} {sl['fix_version']}. Agree two or three follow-up actions with owners.",
        [sl["ticket"], sl["root"], f"{sl['affected']} customers", sl["slot"]["ref"]],
        [e["name"] for e in att], "450-650 words",
        meta=dict(type="incident_review", product=sl["pname"], attendees=[role(e) for e in att]))

# --- pricing review
price_date = workday(d("2026-05-12"))
artifact("meeting", price_date, "Pricing review",
         "Pricing review for the next financial year. Decisions: the Growth plan list price rises from "
         "USD 1,000 to USD 1,200 per month from 1 July 2026; the Starter plan stays at USD 300 per month; the "
         "Enterprise plan keeps its minimum annual commitment of USD 150,000. Discuss competitor pressure "
         "and discounting rules without naming any real company.",
         ["USD 1,200 per month", "1 July 2026", "USD 300 per month", "USD 150,000"],
         [ceo["name"], cfo["name"], vps["name"], hcs["name"]], "450-600 words",
         meta=dict(type="pricing_review", attendees=[role(e) for e in [ceo, cfo, vps, hcs]]))

# --- documents
for p in PRODUCTS:
    tm = team[p["key"]]
    rel = releases[p["key"]]
    for vi, r in enumerate(rel):
        vname = f"{p['name']} {r['version']}"
        sso = "SAML 2.0 and OpenID Connect" if r["sso"] else "not supported"
        r["guide"] = artifact(
            "document", r["date"], f"{vname} administration guide",
            f"Administration guide for {vname}, released on {human(r['date'])}. {p['name']} {p['what']}. "
            f"Include a 'Configuration defaults' table with exactly these settings and values: "
            + "; ".join(f"{k} = {v}" for k, v in r["settings"].items())
            + f". List the supported connectors: {', '.join(r['connectors'])}. Single sign-on: {sso}. "
            "Add short sections on installation, roles and permissions, and troubleshooting. "
            "Do not mention any other value for these settings.",
            [vname, human(r["date"]), *r["settings"].values(), *r["connectors"],
             "SAML 2.0" if r["sso"] else "not supported"],
            [tm["em"]["name"]], "600-800 words",
            meta=dict(type="admin_guide", product=p["name"], version=r["version"],
                      author=tm["em"]["name"], status="current" if vi == len(rel) - 1 else "superseded"))
        bullets = [f"{lab} changed from {a} to {b}" for lab, a, b in r["changes"]] + \
                  [f"new connector: {c}" for c in r["added"]] + \
                  (["new: single sign-on with SAML 2.0 and OpenID Connect"] if r["sso_new"] else []) + \
                  [f"new: {f}" for f in r["features"]]
        fixes = [f"fix: {s['title']} ({s['slot']['ref']}, ticket {s['ticket']})" for s in r["fixes"]]
        r["notes"] = artifact(
            "document", r["date"], f"{vname} release notes",
            f"Release notes for {vname}, released on {human(r['date'])}. "
            + ("Changes: " + "; ".join(bullets) + ". " if bullets else "This is mainly a maintenance release. ")
            + ("Fixes: " + "; ".join(fixes) + ". " if fixes else "")
            + "Write a short introduction, then sections for new features, changes and fixes. Keep every "
              "pull request reference and ticket id exactly as given. Do not add other features or fixes.",
            [vname, human(r["date"])] + [x for lab, a, b in r["changes"] for x in (lab, a, b)] + r["added"] +
            (["single sign-on"] if r["sso_new"] else []) + r["features"] +
            [x for s in r["fixes"] for x in (s["title"], s["slot"]["ref"])],
            [tm["em"]["name"], tm["pm"]["name"]], "350-600 words",
            meta=dict(type="release_notes", product=p["name"], version=r["version"], author=tm["pm"]["name"]))

DESIGNS = {
    "lumen": [("Caching query results", ["a per-user result cache", "a shared cache keyed on the user's permission set"], "it keeps cache hit rates high without leaking rows across permission boundaries"),
              ("Storing conversation state", ["server-side sessions", "signed client-side tokens"], "follow-up questions need the full filter history, which is too large for a token"),
              ("Translating questions to SQL dialects", ["one prompt per warehouse dialect", "a single intermediate query form translated per dialect"], "one evaluation set can then cover every supported warehouse")],
    "driftwood": [("Storing column-level lineage", ["a dedicated graph database", "edge tables in PostgreSQL"], "the team already runs PostgreSQL and lineage queries rarely go beyond three hops"),
                  ("Tagging personal data", ["manual tagging only", "pattern-based suggestions confirmed by dataset owners"], "owners stay accountable while tagging effort drops"),
                  ("Scheduling metadata syncs", ["a fixed nightly sync", "incremental syncs triggered by change events"], "large schemas no longer wait a full day for updates")],
    "beacon": [("Evaluating metric alerts", ["evaluating alerts inside the dashboard service", "a separate alert worker queue"], "alerts keep running when dashboards are under heavy load"),
               ("Rendering scheduled reports", ["browser-based rendering", "server-side rendering to PDF"], "exports then match the on-screen layout"),
               ("Handling time zones", ["storing local times", "storing UTC with an explicit offset"], "daylight-saving changes no longer shift schedules")],
}
designs = []
for p in PRODUCTS:
    tm = team[p["key"]]
    statuses = ["Approved", "Approved", "Draft"]
    rng.shuffle(statuses)
    for (topic, options, reason), status in zip(DESIGNS[p["key"]], statuses):
        date = workday(rand_date(START, d("2026-09-30")))
        author = rng.choice([e for e in tm["engs"] if started(e, date)])
        chosen = rng.choice(options)
        rejected = [o for o in options if o != chosen][0]
        must = [topic, chosen, reason, author["name"], status]
        approval = f"Status: {status}. " + (f"Approved by {tm['em']['name']}." if status == "Approved"
                                            else "Not yet approved; open questions remain.")
        if status == "Approved":
            must.append(tm["em"]["name"])
        ds = dict(product=p, topic=topic, chosen=chosen, reason=reason, author=author, status=status,
                  approver=tm["em"] if status == "Approved" else None)
        ds["artifact"] = artifact(
            "document", date, f"Design: {topic} in {p['name']}",
            f"Engineering design document for {p['name']} by {author['name']} on '{topic}'. Context, goals, "
            f"two options ({options[0]}; {options[1]}), trade-offs and a recommendation. The recommendation is "
            f"{chosen} rather than {rejected}, because {reason}. {approval}",
            must, [author["name"], tm["em"]["name"]], "600-900 words",
            meta=dict(type="design_doc", product=p["name"], author=author["name"], status=status.lower()))
        designs.append(ds)

sec_lead = plat_engs[0]
POLICIES = [
    ("Information security policy (version 1)", d("2025-01-15"), "superseded", sec_lead,
     "Company information security policy, version 1. Access to production systems is reviewed every 180 days. "
     "Passwords must be at least 12 characters. Multi-factor authentication is required for all production access. "
     "Company laptops must use full-disk encryption.",
     ["180 days", "12 characters", "full-disk encryption"]),
    ("Information security policy (version 2)", d("2026-02-02"), "current", sec_lead,
     "Company information security policy, version 2, which replaces version 1. Access to production systems is "
     "reviewed every 90 days. Passwords must be at least 14 characters. Hardware security keys are required for "
     "production access. Company laptops must use full-disk encryption. Suspected incidents are reported to the "
     "security lead within 24 hours.",
     ["90 days", "14 characters", "hardware security keys", "24 hours"]),
    ("Support service levels", d("2025-01-10"), "current", hsup,
     "Support service levels by plan and severity, as a table of first-response targets. Enterprise: S1 30 minutes, "
     "S2 2 hours, S3 8 hours, S4 2 working days. Growth: S1 1 hour, S2 4 hours, S3 1 working day, S4 3 working days. "
     "Starter: S1 4 hours, S2 1 working day, S3 2 working days, S4 5 working days. Define each severity level.",
     ["30 minutes", "2 hours", "8 hours", "4 hours", "5 working days"]),
    ("Data retention policy", d("2025-03-03"), "current", counsel,
     "Data retention policy. Support tickets are kept for 3 years. Chat messages are kept for 2 years. Meeting "
     "recordings are deleted after 90 days; transcripts are kept for 2 years. Customer data is purged within 30 days "
     "of the end of a contract.",
     ["3 years", "2 years", "90 days", "within 30 days"]),
    ("On-call handbook", d("2025-04-07"), "current", vpe,
     "Engineering on-call handbook. Each on-call rotation lasts one week and hands over on Mondays at 10:00 IST. "
     "A page not acknowledged within 15 minutes escalates to the engineering manager. Every S1 incident gets a "
     "blameless review within 5 working days.",
     ["one week", "10:00 IST", "15 minutes", "5 working days"]),
    ("Engineering onboarding guide", d("2025-05-05"), "current", vpe,
     f"Onboarding guide for new engineers. In the first week, {plat_em['name']} is the contact for development "
     f"environments and {sec_lead['name']} for access and security keys. New engineers ship a small change in "
     "their first two weeks and join the on-call rotation after three months.",
     [plat_em["name"], sec_lead["name"], "three months"]),
]
policies = {}
for title, date, status, author, brief, must in POLICIES:
    policies[title] = artifact("document", date, title, brief + " Write it as an internal policy document.",
                               must, [author["name"]], "450-700 words",
                               meta=dict(type="policy", author=author["name"], status=status))

# --- chat
CHANNELS = {
    "general": dict(pool=employees, topics=["all-hands logistics", "a lunch-and-learn session", "office facilities",
                    "a team celebration", "a reminder about expense deadlines", "a wellbeing initiative",
                    "a charity drive", "a public holiday rota", "a new meeting-room booking system"]),
    "sales": dict(pool=aes + ses + [vps], topics=["pipeline review", "a security questionnaire from a prospect",
                  "a demo that went well", "pricing questions from a prospect", "a request for a customer reference",
                  "quarter-end forecasting"]),
    "support-escalations": dict(pool=sups + [hsup], topics=["a slow login report that turned out to be a network issue",
                                "a password reset question", "ticket handover between shifts", "a billing question routed to finance",
                                "knowledge-base article updates"]),
    "random": dict(pool=employees, topics=["weekend plans", "a book recommendation", "photos from a team outing",
                   "the coffee machine", "a cricket match", "a cooking competition", "pets"]),
}
for p in PRODUCTS:
    tm = team[p["key"]]
    CHANNELS[f"{p['key']}-eng"] = dict(
        pool=tm["engs"] + [tm["em"], tm["pm"]],
        topics=[f"a red build on main in the {m}" for m in p["modules"][:3]] +
               [f"code review requests for the {m}" for m in p["modules"][3:]] +
               ["a staging deployment", "a flaky test", "a dependency upgrade", "sprint planning"])

threads = []


def thread(channel, start, end, brief, must, authors, n, **extra):
    a = artifact("chat", start, f"#{channel}", brief, must, [e["name"] for e in authors],
                 f"{n} messages", meta=dict(channel=channel, end=end.isoformat()), **extra)
    threads.append(a)
    return a


for sl in storylines:
    tm = team[sl["product"]]
    c = sl["customer"]
    sl["thread"] = thread(
        "support-escalations", sl["opened"], sl["merged"] + TD(days=1),
        f"A support escalation thread. {sl['support']['name']} reports that {c['name']} has hit a problem in "
        f"{sl['pname']} {sl['version']}: {sl['short']}. Ticket {sl['ticket']}, severity {sl['severity']}. "
        f"{tm['em']['name']} or {sl['fixer']['name']} confirms it. Someone shares the workaround in these exact words: "
        f"\"{sl['workaround']}\". Later {sl['fixer']['name']} posts that the fix is {sl['slot']['ref']}, reviewed by "
        f"{sl['reviewer']['name']}, and that it will ship in {sl['pname']} {sl['fix_version']}. "
        "Do not mention the customer's plan.",
        [c["name"], sl["ticket"], sl["workaround"], sl["slot"]["ref"], f"{sl['pname']} {sl['fix_version']}"],
        [sl["support"], tm["em"], sl["fixer"], sl["reviewer"]], rng.randint(6, 9))

joiners = [e for e in employees if d(e["start_date"]) >= START]
for e in joiners:
    thread("general", d(e["start_date"]), d(e["start_date"]),
           f"{hpeople['name']} welcomes {e['name']}, who joins the {e['team']} team in the {e['office']} office as "
           f"{e['title']}. A few colleagues reply with short welcomes.",
           [e["name"], e["team"], e["office"]], [hpeople] + rng.sample(employees[:20], 3), rng.randint(3, 5))
for p in PRODUCTS:
    tm = team[p["key"]]
    for r in releases[p["key"]]:
        thread(f"{p['key']}-eng", r["date"], r["date"],
               f"{tm['em']['name']} announces that {p['name']} {r['version']} is out and links the release notes "
               f"({r['notes']['title']}). Teammates react briefly; one mentions a highlight from the release.",
               [f"{p['name']} {r['version']}"], [tm["em"], tm["pm"]] + tm["engs"][:3], rng.randint(3, 5))
EVENTS = [
    (d("2025-08-18"), "The engineering offsite will be held in Coorg from 15 to 17 October 2025.", ["Coorg", "15 to 17 October 2025"]),
    (d("2026-03-09"), "Hack week runs from 20 to 24 April 2026; teams of up to four people can sign up until 10 April 2026.", ["20 to 24 April 2026", "four people"]),
    (d("2026-09-14"), "The 2026 engineering offsite will be held in Lisbon from 4 to 6 November 2026.", ["Lisbon", "4 to 6 November 2026"]),
]
for date, text, must in EVENTS:
    thread("general", date, date, f"{vpe['name']} announces: {text} People ask a couple of practical questions.",
           must, [vpe, hpeople] + rng.sample(employees[9:40], 3), rng.randint(4, 6))
# everyday chatter: one conversation per channel per month
month = dt.date(START.year, START.month, 1)
while month <= END:
    for ch, spec in CHANNELS.items():
        day = workday(month + TD(days=rng.randint(0, 25)))
        if day > END:
            continue
        pool = [e for e in spec["pool"] if started(e, day)]
        people = rng.sample(pool, min(len(pool), rng.randint(2, 4)))
        topic = rng.choice(spec["topics"])
        mention = ""
        if ch == "sales":
            mention = f" Mention the customer {rng.choice(customers)['name']} once."
        thread(ch, day, day, f"Everyday conversation about {topic}.{mention} Keep it informal and realistic; "
               "no product release numbers, settings values, prices or ticket ids.", [], people, rng.randint(4, 8))
    month = (month + TD(days=32)).replace(day=1)

# --- pull requests
pr_artifacts = []
for repo, slots in pr_slots.items():
    for s in slots:
        if s["kind"] == "story":
            sl = s["story"]
            s["artifact"] = artifact(
                "pr", s["created"], s["title"],
                f"Pull request body (markdown) for '{s['title']}' in {repo}. Describe the bug ({sl['short']}), state the "
                f"root cause in these exact words: \"{sl['root']}\", describe the change and the tests added, and reference "
                f"ticket {sl['ticket']}.", [sl["root"], sl["ticket"]], [], "120-220 words", meta=dict(ref=s["ref"]))
        else:
            s["artifact"] = artifact(
                "pr", s["created"], "",
                f"Invent a realistic, specific pull request for the {s['module']} in the {repo} repository. "
                "Return a short imperative title and a markdown body (what changed, why, how it was tested). "
                "No ticket ids or release numbers.", [], [], "60-150 words", meta=dict(ref=s["ref"]), needs_title=True)
        pr_artifacts.append(s)

# ---------------------------------------------------------------- ids, ordering
artifacts.sort(key=lambda a: (a["date"], a["kind"], a["title"]))
counters = {"document": 0, "meeting": 0, "chat": 0}
for a in artifacts:
    if a["kind"] == "pr":
        a["id"] = a["meta"]["ref"]
        continue
    counters[a["kind"]] += 1
    pre = {"document": "DOC", "meeting": "MTG", "chat": "CHT"}[a["kind"]]
    a["id"] = f"{pre}-{counters[a['kind']]:04d}"
    a["path"] = f"{a['kind']}s/{a['id']}_{slug(a['title'])}.md" if a["kind"] != "chat" else None
for p in PRODUCTS:  # release announcements cite the release notes by id
    for r in releases[p["key"]]:
        for t in threads:
            if t["brief"].startswith(f"{team[p['key']]['em']['name']} announces that {p['name']} {r['version']} is out"):
                t["brief"] = t["brief"].replace(f"({r['notes']['title']})", f"({r['notes']['id']}, {r['notes']['title']})")
                t["must_include"].append(r["notes"]["id"])

# ---------------------------------------------------------------- structured tables
OUT.mkdir(parents=True, exist_ok=True)
write_csv(OUT / "structured" / "employees.csv", employees)
write_csv(OUT / "structured" / "customers.csv", customers)
write_csv(OUT / "structured" / "products.csv", [
    dict(product_id=f"PRD-{i + 1}", name=p["name"], description=f"{p['name']} {p['what']}.", repository=p["repo"],
         engineering_manager=team[p["key"]]["em"]["name"], product_manager=team[p["key"]]["pm"]["name"])
    for i, p in enumerate(PRODUCTS)])
write_csv(OUT / "structured" / "product_versions.csv", [
    dict(version_id=f"{p['repo']}-{r['version']}", product=p["name"], version=r["version"],
         release_date=r["date"].isoformat(), release_notes=r["notes"]["id"], admin_guide=r["guide"]["id"])
    for p in PRODUCTS for r in releases[p["key"]]])
write_csv(OUT / "structured" / "support_tickets.csv", [
    dict(ticket_id=t["id"], customer_id=t["customer"]["customer_id"], customer=t["customer"]["name"],
         product=PRODUCT_BY_KEY[t["pkey"]]["name"], version=t["version"], severity=t["severity"],
         subject=t["subject"], status="Resolved" if t["resolved"] else "Open", opened=t["opened"].isoformat(),
         resolved=t["resolved"].isoformat() if t["resolved"] else "", assignee=t["assignee"]["name"])
    for t in tickets])
write_csv(OUT / "structured" / "deals.csv", [
    dict(deal_id=x["id"], customer_id=x["customer"]["customer_id"], customer=x["customer"]["name"],
         product=x["product"], stage=x["stage"], amount_usd=x["amount"], close_date=x["close"].isoformat(),
         owner=x["owner"]["name"]) for x in deals])

# ---------------------------------------------------------------- questions
pools: dict[str, list] = {"content": [], "people": [], "customer": [], "artifact": []}
unans: dict[str, list] = {"nonexistent_entity": [], "unrecorded_attribute": [], "false_premise": [],
                          "nonexistent_version": []}


def pick(*variants):
    return rng.choice(variants)


def Q(cat, text, answer, evidence, hops, atype, check="text", tags=()):
    tpl = sys._getframe(1).f_lineno  # the call site identifies the question template
    if isinstance(answer, list):
        alist, answer = sorted(answer), "; ".join(sorted(answer))
    else:
        alist = None
    pools[cat].append(dict(question=text, category=cat, answerable=True, answer=answer, answer_list=alist,
                           answer_type=atype, evidence=evidence, hops=hops, check=check, tags=list(tags),
                           _tpl=tpl))


def U(reason, text, probes=(), related=()):
    behaviour = ("point out that the premise is false" if reason == "false_premise"
                 else "say that the information is not in the available sources")
    unans[reason].append(dict(question=text, category="unanswerable", answerable=False, answer=None,
                              answer_list=None, answer_type="none", evidence=list(related), hops=0,
                              check="absent", unanswerable_reason=reason, expected_behaviour=behaviour,
                              probes=list(probes), tags=[]))


emp_id = lambda e: f"employee:{e['employee_id']}"
for sl in storylines:
    pn, sh = sl["pname"], sl["short"]
    th, pr = sl["thread"]["id"], sl["slot"]["ref"]
    notes = next(r["notes"]["id"] for r in releases[sl["product"]] if r["version"] == sl["fix_version"])
    Q("content", pick(f"What workaround was suggested for the {pn} issue where {sh}?",
                      f"In {pn}, {sh}. What workaround did the team suggest?"), sl["workaround"], [th], 1, "text")
    Q("content", pick(f"What was the root cause of the {pn} issue where {sh}?",
                      f"Why did {sh} in {pn}?"), sl["root"], [pr], 1, "text")
    Q("content", f"Which release of {pn} fixed the issue where {sh}?", f"{pn} {sl['fix_version']}", [th, notes], 1, "entity")
    Q("people", pick(f"Who fixed the {pn} issue where {sh}?", f"Which engineer wrote the fix for the {pn} issue where {sh}?"),
      sl["fixer"]["name"], [pr], 1, "entity")
    Q("people", f"Who reviewed the fix for the {pn} issue where {sh}?", sl["reviewer"]["name"], [pr], 1, "entity")
    Q("people", f"Who is the manager of the engineer who fixed the {pn} issue where {sh}?",
      EMP[sl["fixer"]["manager_id"]]["name"], [pr, emp_id(sl["fixer"]), emp_id(EMP[sl["fixer"]["manager_id"]])], 3, "entity")
    Q("people", f"Which support engineer was assigned ticket {sl['ticket']}?", sl["support"]["name"], [f"ticket:{sl['ticket']}"], 1, "entity")
    Q("customer", pick(f"Which customer reported that {sh} in {pn}?", f"Which customer hit the {pn} issue where {sh}?"),
      sl["customer"]["name"], [th], 1, "entity")
    Q("customer", f"Which plan is the customer that reported the {pn} issue where {sh} on?",
      sl["customer"]["plan"], [th, f"customer:{sl['customer']['customer_id']}"], 2, "entity")
    Q("artifact", pick(f"Which pull request fixed the {pn} issue where {sh}?", f"Find the pull request that fixes this {pn} bug: {sh}."),
      pr, [pr, th], 1, "id")
    Q("artifact", f"Which support ticket tracks the {pn} issue where {sh}?", sl["ticket"], [f"ticket:{sl['ticket']}", th], 1, "id")
    if sl["severity"] == "S1":
        Q("content", f"How many customers were affected by the S1 incident where {sh} in {pn}?",
          f"{sl['affected']} customers", [sl["review"]["id"]], 1, "number")
        Q("artifact", f"Which meeting reviewed the S1 incident where {sh} in {pn}?", sl["review"]["id"], [sl["review"]["id"]], 1, "id")

for p in PRODUCTS:
    rel = releases[p["key"]]
    tm = team[p["key"]]
    for r in rel:
        vn = f"{p['name']} {r['version']}"
        for lab, val in r["settings"].items():
            Q("content", pick(f"What is the {lab.lower()} in {vn}?", f"In {vn}, what is the default for {lab.lower()}?"),
              val, [r["guide"]["id"]], 1, "number")
        Q("content", pick(f"When was {vn} released?", f"What is the release date of {vn}?"), human(r["date"]), [r["notes"]["id"]], 1, "date")
        Q("content", f"Which connectors does {vn} support?", r["connectors"], [r["guide"]["id"]], 1, "list")
        Q("artifact", pick(f"Find the release notes for {vn}.", f"Which document has the release notes for {vn}?"), r["notes"]["id"], [r["notes"]["id"]], 1, "id")
        for lab, a, b in r["changes"]:
            Q("content", f"Which release of {p['name']} changed the {lab.lower()} from {a} to {b}?", vn, [r["notes"]["id"]], 1, "entity")
        for c in r["added"]:
            Q("content", f"In which release did {p['name']} add the {c} connector?", vn, [r["notes"]["id"]], 1, "entity")
        if r["sso_new"]:
            Q("content", f"Which release of {p['name']} first supported single sign-on?", vn, [r["notes"]["id"]], 1, "entity")
        fv = rng.choice(p["fake_versions"])
        U("nonexistent_version", pick(f"What is the {rng.choice(list(r['settings'])).lower()} in {p['name']} {fv}?",
                                      f"When was {p['name']} {fv} released?",
                                      f"What changed in {p['name']} {fv}?"), probes=[f"{p['name']} {fv}"])
    latest = rel[-1]
    for lab, val in latest["settings"].items():
        changed = len({r["settings"][lab] for r in rel}) > 1
        Q("content", pick(f"What is the current {lab.lower()} in {p['name']}?", f"What is {p['name']}'s {lab.lower()} today?"),
          val, [latest["guide"]["id"]], 1, "number", tags=["freshness"] if changed else [])
    Q("artifact", f"Which document is the current administration guide for {p['name']}?", latest["guide"]["id"],
      [latest["guide"]["id"]], 1, "id", tags=["freshness"])
    for who, label in [(tm["em"], "engineering manager"), (tm["pm"], "product manager"), (tm["designer"], "product designer")]:
        Q("people", pick(f"Who is the {label} for {p['name']}?", f"Who is {p['name']}'s {label}?"), who["name"], [emp_id(who)], 1, "entity")
    for office in OFFICES:
        n = sum(1 for e in tm["engs"] if e["office"] == office)
        if n:
            Q("people", f"How many engineers on the {p['name']} team are based in {office}?", str(n),
              ["employees.csv"], 1, "number", check="computed")

for dec in decisions:
    mid = dec["artifact"]["id"]
    pn, f = dec["pname"], dec["feature"]
    if dec["kind"] == "ship":
        Q("content", f"In which release did the {pn} team plan to ship {f}?", dec["version"], [mid], 1, "entity")
        U("false_premise", pick(f"Why was {f} removed from {pn}?", f"Who decided to withdraw {f} from {pn}?"),
          probes=[f"{f} was removed", f"withdraw {f}"], related=[mid])
    elif dec["kind"] == "beta":
        Q("content", f"How many customers were planned for the {f} beta in {pn}?", f"{dec['beta_n']} customers", [mid], 1, "number")
    else:
        Q("content", f"What did the {pn} team decide about {f}?", "postponed", [mid], 1, "text")
        U("false_premise", f"In which release did {f} ship in {pn}?", probes=[f"{f} ships in"], related=[mid])
    Q("people", f"Who took the action to {dec['task']} in {pn}?", dec["owner"]["name"], [mid], 1, "entity")
    Q("artifact", f"Which meeting recorded the decision about {f} in {pn}?", mid, [mid], 1, "id")

for q in qbrs:
    c, mid = q["customer"], q["artifact"]["id"]
    Q("content", pick(f"What did {c['name']} ask for at their quarterly business review?",
                      f"Which feature did {c['main_contact']} request for {c['name']}?"), q["ask"], [mid], 1, "entity")
    Q("content", f"How many {q['product']} seats did {c['name']} agree to expand to?", f"{q['seats']} seats", [mid], 1, "number")

for ds in designs:
    pn, aid = ds["product"]["name"], ds["artifact"]["id"]
    Q("content", f"Which approach does the {pn} design document on {ds['topic'].lower()} recommend?", ds["chosen"], [aid], 1, "text")
    Q("people", f"Who wrote the {pn} design document on {ds['topic'].lower()}?", ds["author"]["name"], [aid], 1, "entity")
    Q("artifact", f"Find the design document about {ds['topic'].lower()} in {pn}.", aid, [aid], 1, "id")
    if ds["approver"]:
        Q("people", f"Who approved the {pn} design document on {ds['topic'].lower()}?", ds["approver"]["name"], [aid], 1, "entity")
    Q("people", f"Who manages the author of the {pn} design document on {ds['topic'].lower()}?",
      EMP[ds["author"]["manager_id"]]["name"], [aid, emp_id(ds["author"]), emp_id(EMP[ds["author"]["manager_id"]])], 3, "entity")

sec2 = policies["Information security policy (version 2)"]["id"]
sla = policies["Support service levels"]["id"]
ret = policies["Data retention policy"]["id"]
onc = policies["On-call handbook"]["id"]
onb = policies["Engineering onboarding guide"]["id"]
for text, ans, ev, tags in [
    ("How often must access to production systems be reviewed?", "90 days", sec2, ["freshness"]),
    ("What is the minimum password length?", "14 characters", sec2, ["freshness"]),
    ("Within how long must a suspected security incident be reported?", "24 hours", sec2, []),
    ("What is the first-response target for an S1 ticket on the Enterprise plan?", "30 minutes", sla, []),
    ("What is the first-response target for an S3 ticket on the Enterprise plan?", "8 hours", sla, []),
    ("What is the first-response target for an S4 ticket on the Starter plan?", "5 working days", sla, []),
    ("What is the first-response target for an S2 ticket on the Growth plan?", "4 hours", sla, []),
    ("How long are support tickets kept?", "3 years", ret, []),
    ("How long are meeting recordings kept before deletion?", "90 days", ret, []),
    ("How soon is customer data purged after a contract ends?", "within 30 days", ret, []),
    ("How long does an on-call rotation last?", "one week", onc, []),
    ("After how long does an unacknowledged page escalate to the engineering manager?", "15 minutes", onc, []),
    ("When do new engineers join the on-call rotation?", "three months", onb, []),
    ("What is the Growth plan's list price from July 2026?", "USD 1,200 per month", None, []),
    ("What is the minimum annual commitment for the Enterprise plan?", "USD 150,000", None, []),
]:
    if ev is None:
        ev = next(a["id"] for a in artifacts if a["title"] == "Pricing review")
    Q("content", text, ans, [ev], 1, "text", tags=tags)
Q("people", "Who should new engineers contact about development environments in their first week?", plat_em["name"], [onb], 1, "entity")
Q("people", "Who is the contact for access and security keys during onboarding?", sec_lead["name"], [onb], 1, "entity")
Q("artifact", "Which document is the current information security policy?", sec2, [sec2], 1, "id", tags=["freshness"])
for date, text, must in EVENTS:
    tid = next(t["id"] for t in threads if t["date"] == date.isoformat() and must[0] in t["must_include"])
    if "Coorg" in must:
        Q("content", "Where was the 2025 engineering offsite held?", "Coorg", [tid], 1, "entity")
    elif "Lisbon" in must:
        Q("content", "When is the 2026 engineering offsite?", "4 to 6 November 2026", [tid], 1, "date")
    else:
        Q("content", "When was hack week in 2026?", "20 to 24 April 2026", [tid], 1, "date")

for e in joiners:
    tid = next(t["id"] for t in threads if t["meta"]["channel"] == "general"
               and t["date"] == e["start_date"] and e["name"] in t["must_include"])
    Q("people", f"Which team did {e['name']} join, according to the welcome message?", e["team"], [tid], 1, "entity")
for e in rng.sample([x for x in employees if x["manager_id"]], 24):
    Q("people", pick(f"Who does {e['name']} report to?", f"Who is {e['name']}'s manager?"),
      EMP[e["manager_id"]]["name"], [emp_id(e), emp_id(EMP[e["manager_id"]])], 2, "entity")
for e in rng.sample(employees, 16):
    Q("people", pick(f"Which office is {e['name']} based in?", f"Where does {e['name']} work from?"), e["office"], [emp_id(e)], 1, "entity")
    Q("people", f"What is {e['name']}'s job title?", e["title"], [emp_id(e)], 1, "entity")
for t in ["Support", "Customer Success", "Sales"]:
    n = sum(1 for e in employees if e["team"] == t)
    Q("people", f"How many people work in {t}?", str(n), ["employees.csv"], 1, "number", check="computed")

for c in customers:
    cid = f"customer:{c['customer_id']}"
    Q("customer", pick(f"Which plan is {c['name']} on?", f"What subscription plan does {c['name']} have?"), c["plan"], [cid], 1, "entity")
    Q("customer", f"Who is the account executive for {c['name']}?", c["account_executive"], [cid], 1, "entity")
    Q("customer", f"Who is {c['name']}'s customer success manager?", c["customer_success_manager"], [cid], 1, "entity")
    Q("customer", f"What is {c['name']}'s annual recurring revenue?", money(c["arr_usd"]), [cid], 1, "number", check="computed")
    Q("customer", f"Which {COMPANY} products does {c['name']} use?", c["products"].split("; "), [cid], 1, "list")
    Q("customer", f"Who is the main contact at {c['name']}?", c["main_contact"], [cid], 1, "entity")
    if c["renewal_date"]:
        Q("customer", f"When does {c['name']}'s contract renew?", c["renewal_date"], [cid], 1, "date")
    else:
        U("unrecorded_attribute", f"When does {c['name']}'s contract renew?", related=[cid])
    U("unrecorded_attribute", pick(f"How many employees does {c['name']} have?",
                                   f"What is the phone number of {c['main_contact']} at {c['name']}?",
                                   f"How many monthly active users does {c['name']} have?"), related=[cid])
    for pn in [p["name"] for p in PRODUCTS if uses(c, p["name"])][:1]:
        U("false_premise", f"Why did {c['name']} stop using {pn}?", probes=[f"{c['name']} stopped using"], related=[cid])

for ind in INDUSTRIES:
    ent = [c["name"] for c in customers if c["industry"] == ind and c["plan"] == "Enterprise"]
    if ent:
        Q("customer", f"Which {ind.lower()} customers are on the Enterprise plan?", ent, ["customers.csv"], 1, "list", check="computed")
for reg in REGIONS:
    n = sum(1 for c in customers if c["region"] == reg and c["plan"] == "Growth")
    if n:
        Q("customer", f"How many customers in {reg} are on the Growth plan?", str(n), ["customers.csv"], 1, "number", check="computed")
for p in PRODUCTS:
    for y in (2025, 2026):
        won = [x for x in deals if x["product"] == p["name"] and x["stage"] == "Won" and x["close"].year == y]
        if won:
            Q("customer", f"What was the total value of won {p['name']} deals in {y}?", money(sum(x["amount"] for x in won)),
              ["deals.csv"], 1, "number", check="computed")
            Q("customer", f"How many {p['name']} deals were won in {y}?", str(len(won)), ["deals.csv"], 1, "number", check="computed")
for y in (2025, 2026):
    tot = {}
    for x in deals:
        if x["stage"] == "Won" and x["close"].year == y:
            tot[x["owner"]["name"]] = tot.get(x["owner"]["name"], 0) + x["amount"]
    best = sorted(tot.items(), key=lambda kv: -kv[1])
    if len(best) > 1 and best[0][1] != best[1][1]:
        Q("customer", f"Which account executive won the most deal value in {y}?", best[0][0], ["deals.csv"], 1, "entity", check="computed")

for fp in FAKE_PRODUCTS:
    U("nonexistent_entity", pick(f"Who is the product manager for {fp}?", f"When was {fp} first released?",
                                 f"Which customers use {fp}?", f"What is the default query timeout in {fp}?"), probes=[fp])
for fc in FAKE_CUSTOMERS:
    U("nonexistent_entity", pick(f"Which plan is {fc} on?", f"Who is the account executive for {fc}?",
                                 f"What did {fc} ask for at their quarterly business review?"), probes=[fc, fc.split()[0]])
for fpn in FAKE_PEOPLE:
    U("nonexistent_entity", pick(f"Which team does {fpn} work in?", f"Who does {fpn} report to?",
                                 f"Which pull requests did {fpn} review?"), probes=[fpn])
for e in rng.sample(employees, 14):
    U("unrecorded_attribute", pick(f"What is {e['name']}'s salary?", f"What is {e['name']}'s home address?",
                                   f"What is {e['name']}'s date of birth?"), related=[emp_id(e)])
for p in PRODUCTS:
    for r in releases[p["key"]][1:3]:
        U("false_premise", f"Who approved the rollback of {p['name']} {r['version']}?", probes=[f"rollback of {p['name']} {r['version']}", f"rolled back {p['name']} {r['version']}",
                  f"{p['name']} {r['version']} was rolled back"],
          related=[r["notes"]["id"]])
for e in rng.sample(employees, 6):
    U("false_premise", f"Why did {e['name']} leave {COMPANY}?", probes=[f"{e['name']} left", f"{e['name']} is leaving"],
      related=[emp_id(e)])

# ---- multi-source questions: each joins facts that live in different sources
for sl in storylines:
    pn, sh, th, pr, c = sl["pname"], sl["short"], sl["thread"]["id"], sl["slot"]["ref"], sl["customer"]
    cid, tid = f"customer:{c['customer_id']}", f"ticket:{sl['ticket']}"
    rel = next(r for r in releases[sl["product"]] if r["version"] == sl["fix_version"])
    lab = next(iter(rel["settings"]))
    rv, fx = sl["reviewer"], sl["fixer"]
    Q("customer", f"Who is the customer success manager for the customer that reported the {pn} issue where {sh}?",
      c["customer_success_manager"], [th, cid], 2, "entity")
    Q("customer", f"Who is the account executive for the customer that hit the {pn} issue where {sh}?",
      c["account_executive"], [th, cid], 2, "entity")
    Q("people", f"Which office is the engineer who fixed the {pn} issue where {sh} based in?", fx["office"], [pr, emp_id(fx)], 2, "entity")
    Q("people", f"Who manages the engineer who reviewed the fix for the {pn} issue where {sh}?",
      EMP[rv["manager_id"]]["name"], [pr, emp_id(rv), emp_id(EMP[rv["manager_id"]])], 3, "entity")
    Q("content", f"When was the {pn} release that fixed the issue where {sh} released?", human(rel["date"]), [th, rel["notes"]["id"]], 2, "date")
    Q("content", f"What is the {lab.lower()} in the {pn} release that fixed the issue where {sh}?", rel["settings"][lab],
      [th, rel["guide"]["id"]], 2, "number")
    Q("artifact", f"Find the release notes for the {pn} release that fixed the issue where {sh}.", rel["notes"]["id"],
      [th, rel["notes"]["id"]], 2, "id")
    Q("artifact", f"Which document is the administration guide for the {pn} release that fixed the issue where {sh}?",
      rel["guide"]["id"], [th, rel["guide"]["id"]], 2, "id")
    if sl["severity"] == "S1":
        Q("customer", f"Which customer reported the issue discussed in the incident review {sl['review']['id']}?", c["name"],
          [sl["review"]["id"], th], 2, "entity")
        Q("people", f"Who reviewed the fix discussed in the incident review {sl['review']['id']}?", rv["name"],
          [sl["review"]["id"], pr], 2, "entity")
for t in rng.sample(tickets, 40):
    c, tid, cid = t["customer"], f"ticket:{t['id']}", f"customer:{t['customer']['customer_id']}"
    Q("customer", f"Which plan is the customer that raised ticket {t['id']} on?", c["plan"], [tid, cid], 2, "entity")
    Q("customer", f"Who is the customer success manager for the customer behind ticket {t['id']}?",
      c["customer_success_manager"], [tid, cid], 2, "entity")
    sup = t["assignee"]
    Q("people", f"Who manages the support engineer assigned to ticket {t['id']}?", EMP[sup["manager_id"]]["name"],
      [tid, emp_id(sup), emp_id(EMP[sup["manager_id"]])], 3, "entity")
for dec in decisions:
    mid, owner = dec["artifact"]["id"], dec["owner"]
    mgr = EMP[owner["manager_id"]]
    if dec["kind"] == "ship":
        r = next(r for r in releases[dec["product"]] if f"{dec['pname']} {r['version']}" == dec["version"])
        Q("content", f"When was the {dec['pname']} release that was planned to include {dec['feature']} released?",
          human(r["date"]), [mid, r["notes"]["id"]], 2, "date")
        Q("artifact", f"Which release notes cover the {dec['pname']} release that was planned to include {dec['feature']}?",
          r["notes"]["id"], [mid, r["notes"]["id"]], 2, "id")
    Q("people", f"Who manages the person who took the action to {dec['task']} in {dec['pname']}?", mgr["name"],
      [mid, emp_id(owner), emp_id(mgr)], 3, "entity")
    Q("people", f"Which office is the person who took the action to {dec['task']} based in?", owner["office"],
      [mid, emp_id(owner)], 2, "entity")
for ds in designs:
    aid, au = ds["artifact"]["id"], ds["author"]
    Q("people", f"Which office is the author of the {ds['product']['name']} design document on {ds['topic'].lower()} based in?",
      au["office"], [aid, emp_id(au)], 2, "entity")
seat_keys = collections.Counter((q["product"], q["seats"]) for q in qbrs)
for q in qbrs:
    c = q["customer"]
    if seat_keys[(q["product"], q["seats"])] == 1 and c["renewal_date"]:
        Q("customer", f"When does the contract renew for the customer that agreed to expand {q['product']} to {q['seats']} seats?",
          c["renewal_date"], [q["artifact"]["id"], f"customer:{c['customer_id']}"], 2, "date")
for c in rng.sample(customers, 12):
    csm = BY_NAME[c["customer_success_manager"]]
    Q("people", f"Who manages {c['name']}'s customer success manager?", EMP[csm["manager_id"]]["name"],
      [f"customer:{c['customer_id']}", emp_id(csm), emp_id(EMP[csm["manager_id"]])], 3, "entity")
for y in (2025, 2026):
    for ind in INDUSTRIES:
        won = [x for x in deals if x["stage"] == "Won" and x["close"].year == y and x["customer"]["industry"] == ind]
        if won:
            Q("customer", f"What was the total value of deals won with {ind.lower()} customers in {y}?",
              money(sum(x["amount"] for x in won)), ["deals.csv", "customers.csv"], 2, "number", check="computed")
    for reg in REGIONS:
        won = [x for x in deals if x["stage"] == "Won" and x["close"].year == y and x["customer"]["region"] == reg]
        if won:
            Q("customer", f"How many deals were won with customers in {reg} in {y}?", str(len(won)),
              ["deals.csv", "customers.csv"], 2, "number", check="computed")

TARGET = {"content": 75, "people": 65, "customer": 55, "artifact": 55}
MULTI_SHARE = 0.5          # share of answerable questions that need more than one source
U_TARGET = 40


def balanced(items, n):
    """Draw n items spread evenly over the templates that made them."""
    by_tpl = collections.defaultdict(list)
    for it in items:
        by_tpl[it["_tpl"]].append(it)
    groups = [rng.sample(v, len(v)) for _, v in sorted(by_tpl.items())]
    out = []
    while len(out) < n and any(groups):
        for g in groups:
            if g and len(out) < n:
                out.append(g.pop())
    return out


# Once the text exists, a multi-source question whose answer already sits in its first
# source is really single-source: relabel it, so the multi-source share stays honest.
if (OUT / "chat" / "threads.jsonl").exists():
    from common import load_corpus
    _corpus = {k: v.lower() for k, v in load_corpus().items()}
    for _pool in pools.values():
        for q in _pool:
            if q["hops"] > 1 and q["check"] == "text" and \
                    any(a.lower() in _corpus.get(q["evidence"][0], "") for a in (q["answer_list"] or [q["answer"]])):
                q["hops"] = 1

questions = []
for cat, n in TARGET.items():
    multi = [q for q in pools[cat] if q["hops"] > 1]
    single = [q for q in pools[cat] if q not in multi]
    m = min(len(multi), round(n * MULTI_SHARE))
    questions += balanced(multi, m) + balanced(single, n - m)
for q in questions:
    q.pop("_tpl", None)
for reason, items in unans.items():
    questions += rng.sample(items, min(U_TARGET, len(items)))
rng.shuffle(questions)
for i, q in enumerate(questions, start=1):
    q["id"] = f"Q{i:04d}"
    q["split"] = "dev" if rng.random() < 0.2 else "test"

# every text answer must be a must-include string of one of its evidence artifacts
by_id = {a["id"]: a for a in artifacts}
pr_meta = {s["ref"]: [s["author"]["name"]] + [r["name"] for r in s["reviewers"]]
           for slots in pr_slots.values() for s in slots}  # written from metadata, not by the model
for q in questions:
    if q["answerable"] and q["check"] == "text":
        items = q["answer_list"] or [q["answer"]]
        for it in items:
            ok = any(it in by_id[e]["must_include"] or it == e or it in pr_meta.get(e, [])
                     for e in q["evidence"] if e in by_id) or \
                 any(":" in e for e in q["evidence"])  # structured rows are written verbatim above
            assert ok, (q["question"], it, q["evidence"])

BUILD.mkdir(parents=True, exist_ok=True)
plan = dict(company=COMPANY, company_brief=COMPANY_BRIEF, seed=SEED,
            employees=[e["name"] for e in employees],
            artifacts=[{k: v for k, v in a.items()} for a in artifacts],
            pull_requests=[dict(repo=s["repo"], number=s["number"], author=s["author"]["name"],
                                reviewers=[r["name"] for r in s["reviewers"]], state=s["state"],
                                created_at=s["created"].isoformat(),
                                merged_at=s["merged"].isoformat() if s["merged"] else None,
                                ticket=s.get("ticket"), title=s.get("title"),
                                labels=(["bug"] if s["kind"] == "story" else [s["module"].replace(" ", "-")]))
                           for slots in pr_slots.values() for s in slots])
PLAN.write_text(json.dumps(plan, indent=1, default=str), encoding="utf-8")
QUESTIONS.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in questions), encoding="utf-8")

kinds = {}
for a in artifacts:
    kinds[a["kind"]] = kinds.get(a["kind"], 0) + 1
print(f"employees {len(employees)}, customers {len(customers)}, tickets {len(tickets)}, deals {len(deals)}")
print("artifacts:", kinds)
print("question pools:", {k: len(v) for k, v in pools.items()}, {k: len(v) for k, v in unans.items()})
print(f"questions written: {len(questions)}")
