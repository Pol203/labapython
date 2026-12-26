import json
import os
from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from booking import BookingError, BookingService


def _load_rooms() -> list[str]:
    path = Path(os.environ.get("APP_CONFIG", "examples/config.json"))
    with path.open(encoding="utf-8") as f:
        return list(json.load(f)["rooms"])


service = BookingService(_load_rooms())

app = FastAPI(title="Meeting Room Booking")


class BookingRequest(BaseModel):
    model_config = ConfigDict(strict=True)
    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    room: str
    start: int
    end: int


def _error(code: str, status: int) -> JSONResponse:
    return JSONResponse(status_code=status, content={"detail": code})


@app.post("/bookings", status_code=201)
def create_booking(req: BookingRequest):
    try:
        service.create(req.id, req.room, req.start, req.end)
    except BookingError as e:
        return _error(e.code, e.status)
    return {"id": req.id}


@app.delete("/bookings/{booking_id}")
def cancel_booking(booking_id: str):
    try:
        service.cancel(booking_id)
    except BookingError as e:
        return _error(e.code, e.status)
    return Response(status_code=204)


@app.get("/state")
def get_state():
    return {"active_ids": service.active_ids()}
