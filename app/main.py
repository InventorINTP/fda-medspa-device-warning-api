from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Query

from . import engine
from .common import DISCLAIMER, VENDOR, require_auth

app = FastAPI(title="FDA MedSpa Device Warning API", version="1.0.0",
              description=f"510(k), MAUDE, recalls and warning letters for aesthetic and medical devices, by {VENDOR}." + "\n\n" + DISCLAIMER)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": app.version}


@app.get("/v1/devices/lookup", dependencies=[Depends(require_auth)])
def lookup(q: str = Query(min_length=2, max_length=100, description="Device, brand or manufacturer"),
           firm: str = Query(default="", max_length=100, description="Legal firm name for warning letters"),
           limit: int = Query(default=10, ge=1, le=50)) -> dict:
    try:
        return engine.lookup(q, firm, limit)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
