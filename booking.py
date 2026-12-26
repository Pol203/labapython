class BookingError(Exception):
    def __init__(self, status: int, code: str) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
class BookingService:
    def __init__(self, rooms: list[str]) -> None:
        self._rooms: set[str] = set(rooms)
        self._active: dict[str, dict] = {}
        self._used_ids: set[str] = set()

    def create(self, booking_id: str, room: str, start: int, end: int) -> None:
        if booking_id in self._used_ids:
            raise BookingError(409, "duplicate_id")
        if room not in self._rooms:
            raise BookingError(404, "unknown_room")
        if not (0 <= start < end <= 24):
            raise BookingError(422, "interval incorrect")
        for b in self._active.values():
            if b["room"] == room and start < b["end"] and b["start"] < end:
                raise BookingError(409, "overlap")
        self._active[booking_id] = {"room": room, "start": start, "end": end}
        self._used_ids.add(booking_id)

    def cancel(self, booking_id: str) -> None:
        if booking_id not in self._active:
            raise BookingError(404, "not_active")
        del self._active[booking_id]

    def active_ids(self) -> list[str]:
        return sorted(self._active.keys())

    def reset(self) -> None:
        self._active.clear()
        self._used_ids.clear()