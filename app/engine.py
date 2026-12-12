"""FDA device intelligence: 510(k), MAUDE, recalls (openFDA) and warning letters (FDA Data Dashboard)."""
from __future__ import annotations

import os
import re

import httpx

from .common import DISCLAIMER, VENDOR, SourceError, TTLCache, fetch, json_of, make_client, source

OPENFDA = "https://api.fda.gov/device"
DASHBOARD = "https://api-datadashboard.fda.gov/v1/compliance_actions"
DASH_REF = "https://datadashboard.fda.gov/oii/api/index.htm"
cache = TTLCache(ttl=21600)


def clean_term(term: str) -> str:
    """Strip Lucene syntax so user input cannot alter the query."""
    return " ".join(re.sub(r"[^\w\s.&'-]", " ", term or "").split())[:100]


def query(client: httpx.Client, path: str, search: str, limit: int, count: str | None = None) -> dict:
    params = {"search": search}
    params.update({"count": count} if count else {"limit": limit})
    if os.getenv("OPENFDA_API_KEY"):
        params["api_key"] = os.environ["OPENFDA_API_KEY"]
    response = fetch(client, "GET", f"{OPENFDA}/{path}.json", params=params, ok404=True)
    if response is None:  # openFDA answers 404 for zero matches
        return {"total": 0, "results": []}
    body = json_of(response)
    if "results" not in body:
        raise SourceError("unexpected openFDA response shape")
    total = body.get("meta", {}).get("results", {}).get("total", len(body["results"]))
    return {"total": total, "results": body["results"]}


def any_of(fields: list[str], term: str) -> str:
    return " ".join(f'{f}:"{term}"' for f in fields)  # space = OR in openFDA


def clearances(client, term, limit):
    data = query(client, "510k", any_of(["device_name", "applicant", "openfda.device_name"], term), limit)
    keep = ("k_number", "device_name", "applicant", "decision_date", "decision_description", "product_code")
    return {"total": data["total"], "records": [{k: r.get(k) for k in keep} for r in data["results"]]}


def adverse_events(client, term, limit):
    search = any_of(["device.brand_name", "device.manufacturer_d_name", "device.generic_name"], term)
    data = query(client, "event", search, limit)
    records = [{
        "report_number": r.get("report_number"), "date_received": r.get("date_received"),
        "event_type": r.get("event_type"),
        "devices": [{"brand_name": d.get("brand_name"), "manufacturer": d.get("manufacturer_d_name")}
                    for d in r.get("device", [])],
    } for r in data["results"]]
    by_type = query(client, "event", search, limit, count="event_type.exact")["results"] if data["total"] else []
    return {"total": data["total"],
            "by_event_type": {(b.get("term") or "unspecified"): b["count"] for b in by_type}, "records": records,
            "caveat": "MAUDE reports are unverified, may be duplicated, and do not establish that the device caused the event."}


def recalls(client, term, limit):
    data = query(client, "recall", any_of(["recalling_firm", "product_description"], term), limit)
    keep = ("res_event_number", "recalling_firm", "product_description", "reason_for_recall",
            "event_date_initiated", "recall_status")
    return {"total": data["total"], "records": [{k: r.get(k) for k in keep} for r in data["results"]]}


def warning_letters(client, firm, limit):
    headers = {"Authorization-User": os.environ["FDA_DASHBOARD_USER"],
               "Authorization-Key": os.environ["FDA_DASHBOARD_KEY"]}
    payload = {"filters": {"LegalName": [firm], "ActionType": ["Warning Letter"]},
               "sort": "ActionTakenDate", "sortorder": "DESC", "start": 1, "rows": limit, "columns": [],
               "returntotalcount": True}
    body = json_of(fetch(client, "POST", DASHBOARD, json=payload, headers=headers))
    code = str(body.get("statuscode"))
    if code == "412":
        return {"total": 0, "records": []}
    if code in ("400", "200"):  # the Data Dashboard answers 400 in the body for a successful query
        return {"total": body.get("totalrecordcount", body.get("resultcount", 0)), "records": body.get("result") or []}
    if code == "401":
        raise SourceError("FDA Data Dashboard rejected the credentials (401) — the key is registered to another email")
    raise SourceError(f"FDA Data Dashboard status code {code}")


def lookup(term: str, firm: str = "", limit: int = 10, client: httpx.Client | None = None) -> dict:
    client = client or make_client()
    term, firm = clean_term(term), clean_term(firm)
    if len(term) < 2:
        raise ValueError("query must contain at least 2 searchable characters")
    limit = max(1, min(limit, 50))
    sections, sources = {}, []
    jobs = [("clearances_510k", "openFDA device 510(k)", clearances),
            ("adverse_events_maude", "openFDA device adverse events (MAUDE)", adverse_events),
            ("recalls", "openFDA device recalls", recalls)]
    for key, name, function in jobs:
        try:
            sections[key] = cache.get(f"{key}:{term}:{limit}", lambda f=function: f(client, term, limit))
            sources.append(source(name, "US", "checked", url="https://open.fda.gov/apis/device/"))
        except SourceError as exc:
            sources.append(source(name, "US", "error", str(exc), "https://open.fda.gov/apis/device/"))
    name = "FDA Data Dashboard compliance actions (warning letters)"
    if not (os.getenv("FDA_DASHBOARD_USER") and os.getenv("FDA_DASHBOARD_KEY")):
        sources.append(source(name, "US", "not_configured", "Set FDA_DASHBOARD_USER + FDA_DASHBOARD_KEY", DASH_REF))
    else:
        try:
            sections["warning_letters"] = warning_letters(client, firm or term, limit)
            sources.append(source(name, "US", "checked", "Matched on firm legal name; letter text not included.", DASH_REF))
        except SourceError as exc:
            sources.append(source(name, "US", "error", str(exc), DASH_REF))
    return {"query": term, "firm": firm or term,
            "complete": all(s["status"] == "checked" for s in sources),
            "summary": {k: v["total"] for k, v in sections.items()},
            **sections, "sources": sources,
            "note": "A 510(k) is a clearance, not an approval. Zero results may reflect a different legal or trade name.",
            "disclaimer": DISCLAIMER, "provider": VENDOR}
