# FDA MedSpa Device Warning API

*by ClearLabel Labs / InventorINTP*

[![RapidAPI — free tier 100 requests/month](https://img.shields.io/badge/RapidAPI-Try%20free%20%C2%B7%20100%20req%2Fmo-0072FF?logo=rapid&logoColor=white)](https://rapidapi.com/inventorintp/api/fda-medspa-device-warning-api)

**▶ Try it on RapidAPI — free tier 100 requests/month, hosted and key-managed by RapidAPI:** <https://rapidapi.com/inventorintp/api/fda-medspa-device-warning-api>

### 30-second quickstart (RapidAPI — no deploy)

Subscribe to the free BASIC plan on [RapidAPI](https://rapidapi.com/inventorintp/api/fda-medspa-device-warning-api), copy your `x-rapidapi-key`, then run:

```bash
curl -s -G "https://fda-medspa-device-warning-api.p.rapidapi.com/v1/devices/lookup" \
  -H "x-rapidapi-host: fda-medspa-device-warning-api.p.rapidapi.com" \
  -H "x-rapidapi-key: YOUR_RAPIDAPI_KEY" \
  --data-urlencode "q=Lumenis" --data-urlencode "limit=3"
```

```python
import requests

response = requests.get(
    "https://fda-medspa-device-warning-api.p.rapidapi.com/v1/devices/lookup",
    headers={
        "x-rapidapi-host": "fda-medspa-device-warning-api.p.rapidapi.com",
        "x-rapidapi-key": "YOUR_RAPIDAPI_KEY",
    },
    params={"q": "Lumenis", "limit": 3},
    timeout=60,
)
print(response.json()["summary"])
# → {"clearances_510k": 85, "adverse_events_maude": 5569, "recalls": 19}
```

**Plans**

| Plan | Price | Requests / month |
|---|---|---|
| BASIC | $0 | 100 |
| PRO | $19 | 2,000 |
| ULTRA | $79 | 15,000 |

Quotas are enforced per month with no overage fee: a request beyond the quota is refused until the next period. The free-tier backend runs on a Render instance that may sleep when idle, so the first call after a quiet period can take ~15–30 s; later calls are fast.


## Know the device before you buy it

Before a clinic signs for an energy-based device, or a distributor takes on a line, the FDA record is spread across several systems. One query returns 510(k) clearances, MAUDE adverse event reports, recalls and, with a free key, warning letter actions against the firm.

**Built for** MedSpa operators and buyers, medtech distributors, due-diligence teams and insurers.

- One brand or manufacturer query, four FDA datasets
- Event counts by type, with MAUDE's limits stated in the response
- An outage is reported as an outage, never as zero events

> **Disclaimer.** This API provides automated screening / reference lookup only and does NOT constitute legal, regulatory, medical, or compliance advice. Absence of a match ('not found' / 'pass') does not guarantee legal compliance or absence of restrictions. Users are solely responsible for independent verification against official sources and qualified legal counsel.


## Run locally (self-host)

```bash
pip install -r requirements-dev.txt
pytest
uvicorn app.main:app --port 8000      # docs at /docs
```

| Item | Value |
|---|---|
| Health | `GET /health` |
| Main endpoint | `GET /v1/devices/lookup?q=...&firm=...&limit=10` |
| Spec | `openapi.yaml` (OpenAPI 3.0.3; regenerate with `python scripts/gen_openapi.py`) |
| Auth | Set `API_KEY` (header `X-API-Key`) or `RAPIDAPI_PROXY_SECRET`. **If neither is set the API is open.** |
| Config | See `.env.example` (export the variables; the file is not auto-loaded) |


**Apify:** `apify push` from this folder, then `python examples/call_actor.py <user>/<actor>`.

## Example

Captured from a live run on 2026-12-12 against openFDA (real devices, real reports). No Data Dashboard credentials were held, so the warning-letter source reports `not_configured` and `complete` is false.

Request:

```
GET /v1/devices/lookup?q=Lumenis&limit=3
```

Response:

```json
{
  "query": "Lumenis",
  "firm": "Lumenis",
  "complete": false,
  "summary": {
    "clearances_510k": 85,
    "adverse_events_maude": 5569,
    "recalls": 19
  },
  "clearances_510k": {
    "total": 85,
    "records": [
      {
        "k_number": "K151109",
        "device_name": "Lumenis Smart532 Laser System",
        "applicant": "Lumenis, Inc.",
        "decision_date": "2015-10-30",
        "decision_description": "Substantially Equivalent",
        "product_code": "GEX"
      },
      {
        "k_number": "K903689",
        "device_name": "COHERENT DIODE PHOTOCOAGULATOR",
        "applicant": "Lumenis, Inc.",
        "decision_date": "1990-09-20",
        "decision_description": "Substantially Equivalent",
        "product_code": "GEX"
      },
      {
        "k_number": "K022181",
        "device_name": "NOVUS VARIA OPHTHALMIC LASER AND DELIVERY DEVICES WITH ACCESSORIES",
        "applicant": "Lumenis, Inc.",
        "decision_date": "2002-10-01",
        "decision_description": "Substantially Equivalent",
        "product_code": "GEX"
      }
    ]
  },
  "adverse_events_maude": {
    "total": 5569,
    "by_event_type": {
      "Malfunction": 4066,
      "Injury": 1290,
      "Other": 155,
      "unspecified": 44,
      "Death": 14
    },
    "records": [
      {
        "report_number": "2914019-2007-00060",
        "date_received": "20071130",
        "event_type": "Malfunction",
        "devices": [
          {
            "brand_name": "SLIMLINE EZ SINGLE USE",
            "manufacturer": "LUMENIS, INC."
          }
        ]
      },
      {
        "report_number": "2914019-2008-00012",
        "date_received": "20080227",
        "event_type": "Injury",
        "devices": [
          {
            "brand_name": "ULTRAPULSE ENCORE",
            "manufacturer": "LUMENIS, LTD."
          }
        ]
      },
      {
        "report_number": "2914019-2008-00011",
        "date_received": "20080227",
        "event_type": "Injury",
        "devices": [
          {
            "brand_name": "ULTRAPULSE ENCORE",
            "manufacturer": "LUMENIS LTD."
          }
        ]
      }
    ],
    "caveat": "MAUDE reports are unverified, may be duplicated, and do not establish that the device caused the event."
  },
  "recalls": {
    "total": 19,
    "records": [
      {
        "res_event_number": "36188",
        "recalling_firm": "Lumenis Inc.",
        "product_description": "Lumenis brand DuoTome SideLite 550 Micron Delivery System; laser systems for ablating soft tissue.  \nCatalog Number: 0641-800-01; Manufactured by Lumenis, Inc., 2400 Condensa Street, Santa Clara, CA",
        "reason_for_recall": "Device lacks the black indicator markings on the metal tip and there is the potential for fiber degradation (detachment of the metal cap, and the fiber lasing straight) during use.",
        "event_date_initiated": "2006-08-29",
        "recall_status": "Terminated"
      },
      {
        "res_event_number": "88863",
        "recalling_firm": "Lumenis, Inc.",
        "product_description": "IPL Coupling Gel, I L (AX1009013), 12 pack of 0.25 L (AX1009018), 6 pack of 1 L (AX1009019 or AX1009063); and IPL Coupling Gel or EcoGel 200, 0.25 L (AX1009012) manufactured by Eco-Med Pharmaceutical",
        "reason_for_recall": "Ultrasound gels and lotions manufactured by Eco-Med Pharmaceutical, Inc. may contain bacterial contamination. On August 18, 2021, FDA published a Letter to Health Care Providers to further address this issue: https://www.fda.gov/medical-devices/letters-health-care-providers/stop-using-all-eco-med-ultrasound-gels-and-lotions-due-risk-bacterial-contamination-letter-health.",
        "event_date_initiated": "2021-10-14",
        "recall_status": "Terminated"
      },
      {
        "res_event_number": "75384",
        "recalling_firm": "Lumenis Limited",
        "product_description": "FemTouch delivery system includes the FemTouch Kit (AC-1007415) and FemTouch\" Tip (SPSA-20002590)\n\nProvide fractional treatments in gynecology.",
        "reason_for_recall": "The cleaning instructions provided in FemTouch Operator's Manual might be ineffective for a fully assembled device and may lead to a potential for cross-contamination.",
        "event_date_initiated": "2016-09-25",
        "recall_status": "Terminated"
      }
    ]
  },
  "sources": [
    {
      "source": "openFDA device 510(k)",
      "jurisdiction": "US",
      "status": "checked",
      "detail": "",
      "reference": "https://open.fda.gov/apis/device/"
    },
    {
      "source": "openFDA device adverse events (MAUDE)",
      "jurisdiction": "US",
      "status": "checked",
      "detail": "",
      "reference": "https://open.fda.gov/apis/device/"
    },
    {
      "source": "openFDA device recalls",
      "jurisdiction": "US",
      "status": "checked",
      "detail": "",
      "reference": "https://open.fda.gov/apis/device/"
    },
    {
      "source": "FDA Data Dashboard compliance actions (warning letters)",
      "jurisdiction": "US",
      "status": "not_configured",
      "detail": "Set FDA_DASHBOARD_USER + FDA_DASHBOARD_KEY",
      "reference": "https://datadashboard.fda.gov/oii/api/index.htm"
    }
  ],
  "note": "A 510(k) is a clearance, not an approval. Zero results may reflect a different legal or trade name.",
  "disclaimer": "This API provides automated screening / reference lookup only and does NOT constitute legal, regulatory, medical, or compliance advice. Absence of a match ('not found' / 'pass') does not guarantee legal compliance or absence of restrictions. Users are solely responsible for independent verification against official sources and qualified legal counsel.",
  "provider": "ClearLabel Labs / InventorINTP"
}
```
## Live verification (2026-12-12)

`GET /v1/devices/lookup?q=Lumenis&limit=3` against the real endpoints:

| Dataset | Answer |
|---|---|
| openFDA `device/510k` | 85 clearances. Top record K151109 "Lumenis Smart532 Laser System", applicant Lumenis, Inc., 2015-10-30, GEX. |
| openFDA `device/event` (MAUDE) | 5,569 reports: Malfunction 4,066, Injury 1,290, Other 155, unspecified 44, Death 14. |
| openFDA `device/recall` | 19 recalls, e.g. res 36188 DuoTome SideLite 550 micron delivery system. |
| FDA Data Dashboard | `not_configured` — see below. |

## Data sources and credentials

| Source | Origin | Status |
|---|---|---|
| 510(k), MAUDE, recalls | openFDA device API, `https://api.fda.gov/device/{510k|event|recall}.json` | **Live.** No key needed for light use; `OPENFDA_API_KEY` only raises the daily quota. |
| Warning letters and other compliance actions | FDA Data Dashboard `https://api-datadashboard.fda.gov/v1/compliance_actions` | **Needs a key you have to request.** A call without credentials answers HTTP 401 `{"statuscode":401,"message":"Not Authorized."}`. FDA issues an `Authorization-Key` by email after a request in the [OII Unified Logon](https://datadashboard.fda.gov/oii/unifiedlogon/index.htm) application (email, first name, last name, organization — "Self"/"Consumer" allowed). Set `FDA_DASHBOARD_USER` (that email) and `FDA_DASHBOARD_KEY`. |

Two behaviours worth knowing:

- `complete` is true only when every source was actually read. An outage or a missing key never counts as zero.
- The Data Dashboard returns HTTP 200 with an application-level `statuscode` in the body. 400 means the query
  succeeded, 412 means no rows, 401 means the key is not valid for that email. The 400 = success convention is
  **unverified against a live key** — confirm it on the first authenticated call.

## Known limitations

- 510(k) is a clearance, not an approval.
- openFDA without a key: 240 requests/min, 1,000/day per IP ([limits](https://open.fda.gov/apis/authentication/)); each uncached lookup uses 4.
- Trade names often differ from legal firm names.
- Warning letter text is not returned, only the action record.

## Disclaimer

This API provides automated screening / reference lookup only and does NOT constitute legal, regulatory, medical, or compliance advice. Absence of a match ('not found' / 'pass') does not guarantee legal compliance or absence of restrictions. Users are solely responsible for independent verification against official sources and qualified legal counsel.

Every response repeats this text in its `disclaimer` field.

---

## More regulatory APIs from ClearLabel Labs

| API | What it screens | RapidAPI |
|---|---|---|
| **Regulatory Data API** | Korea MFDS cosmetics + food recalls / inspection failures / enforcement, openFDA aesthetic devices, SEC EDGAR — REST + MCP | [Try free](https://rapidapi.com/inventorintp/api/regulatory-data-api) |
| **Global Cosmetic Compliance API** | Cosmetic ingredients across US, EU CosIng and Korea MFDS Notice 2026-19 | [Try free](https://rapidapi.com/inventorintp/api/global-cosmetic-compliance-api) |
| **Global Supplement Compliance API** | Supplement ingredients and disease claims (US FDA / EU / Korea) | [Try free](https://rapidapi.com/inventorintp/api/global-supplement-compliance-api) |
| **FDA MedSpa Device Warning API** | 510(k) clearances, MAUDE adverse events, recalls, warning letters | [Try free](https://rapidapi.com/inventorintp/api/fda-medspa-device-warning-api) |
| **US Healthcare HIPAA FTC Guard** | HIPAA PHI and FTC 16 CFR 465 pre-publication check for review replies and promotions | [Try free](https://rapidapi.com/inventorintp/api/us-healthcare-hipaa-ftc-guard) |
| **Global Sanctions KYB Bridge** | OFAC SDN, EU list, GLEIF LEI, Korea NTS/FSC registry | [Try free](https://rapidapi.com/inventorintp/api/global-sanctions-kyb-bridge) |
| **Korea Supplement Verify API** | 46,807 MFDS health-functional-food products | [Try free](https://rapidapi.com/inventorintp/api/korea-supplement-verify-api1) |
| **Korea Business Verify API** | NTS business registration status, single + batch (100) | [Try free](https://rapidapi.com/inventorintp/api/korea-business-verify-api) |

All are free to try (100 requests / month) and live on RapidAPI.
