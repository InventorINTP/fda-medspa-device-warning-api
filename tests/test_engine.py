import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import engine
from app.common import make_client
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for name in ("OPENFDA_API_KEY", "FDA_DASHBOARD_USER", "FDA_DASHBOARD_KEY", "API_KEY", "RAPIDAPI_PROXY_SECRET"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("RETRY_SLEEP", "0")
    engine.cache._data.clear()


def mock(handler):
    return make_client(httpx.MockTransport(handler))


def openfda(request):
    path = request.url.path
    if "count" in request.url.params:
        return httpx.Response(200, json={"results": [{"term": "Injury", "count": 2}]})
    row = {"510k.json": {"k_number": "K000000", "device_name": "Example Laser"},
           "event.json": {"report_number": "R1", "event_type": "Injury", "device": [{"brand_name": "EXAMPLE"}]},
           "recall.json": {"recalling_firm": "Example Devices"}}[path.rsplit("/", 1)[1]]
    return httpx.Response(200, json={"meta": {"results": {"total": 1}}, "results": [row]})


def dash_env(monkeypatch):
    monkeypatch.setenv("FDA_DASHBOARD_USER", "user@example.com")
    monkeypatch.setenv("FDA_DASHBOARD_KEY", "SECRETKEY")


def test_health():
    assert client.get("/health").status_code == 200


def test_combined_lookup():
    out = engine.lookup("example laser", client=mock(openfda))
    assert out["summary"] == {"clearances_510k": 1, "adverse_events_maude": 1, "recalls": 1}
    assert out["adverse_events_maude"]["by_event_type"] == {"Injury": 2}


def test_incomplete_without_dashboard_key():
    out = engine.lookup("example", client=mock(openfda))
    assert out["complete"] is False and out["sources"][-1]["status"] == "not_configured"


def test_404_means_zero():
    out = engine.lookup("nothing here", client=mock(lambda r: httpx.Response(404)))
    assert set(out["summary"].values()) == {0}


def test_server_error_is_not_zero():
    out = engine.lookup("example", client=mock(lambda r: httpx.Response(500)))
    assert out["summary"] == {} and all(s["status"] != "checked" for s in out["sources"])


def test_injection_is_stripped():
    assert engine.clean_term('x" AND applicant:*') == "x AND applicant"


def test_short_query_rejected():
    with pytest.raises(ValueError):
        engine.lookup('"*', client=mock(openfda))


def test_warning_letters_success(monkeypatch):
    dash_env(monkeypatch)

    def handler(request):
        if request.url.host == "api-datadashboard.fda.gov":
            assert json.loads(request.content)["filters"]["ActionType"] == ["Warning Letter"]
            assert request.headers["Authorization-Key"] == "SECRETKEY"
            return httpx.Response(200, json={"statuscode": 400, "totalrecordcount": 1,
                                             "result": [{"LegalName": "Example Devices"}]})
        return openfda(request)

    out = engine.lookup("example", client=mock(handler))
    assert out["complete"] and out["summary"]["warning_letters"] == 1
    assert "SECRETKEY" not in str(out)


def test_warning_letters_no_results(monkeypatch):
    dash_env(monkeypatch)
    handler = mock(lambda r: httpx.Response(200, json={"statuscode": 412}))
    assert engine.warning_letters(handler, "x", 5) == {"total": 0, "records": []}


def test_warning_letters_bad_status(monkeypatch):
    dash_env(monkeypatch)

    def handler(request):
        if request.url.host == "api-datadashboard.fda.gov":
            return httpx.Response(200, json={"statuscode": 401})
        return openfda(request)

    out = engine.lookup("example", client=mock(handler))
    assert out["sources"][-1]["status"] == "error" and "warning_letters" not in out


def test_api_key_not_leaked(monkeypatch):
    monkeypatch.setenv("OPENFDA_API_KEY", "SECRETKEY")
    out = engine.lookup("example", client=mock(lambda r: httpx.Response(403)))
    assert "SECRETKEY" not in str(out)


def test_auth_and_validation(monkeypatch):
    assert client.get("/v1/devices/lookup?q=a").status_code == 422
    monkeypatch.setenv("API_KEY", "k")
    assert client.get("/v1/devices/lookup?q=abc").status_code == 401
