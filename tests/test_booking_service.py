import pytest

from booking import BookingError, BookingService


def make_service() -> BookingService:
    return BookingService(["A", "B"])


def test_create_success():
    s = make_service()
    s.create("b1", "A", 10, 12)
    assert s.active_ids() == ["b1"]


def test_duplicate_id():
    s = make_service()
    s.create("b1", "A", 10, 12)
    with pytest.raises(BookingError) as exc:
        s.create("b1", "B", 10, 12)
    assert exc.value.status == 409
    assert exc.value.code == "duplicate_id"


def test_unknown_room():
    s = make_service()
    with pytest.raises(BookingError) as exc:
        s.create("b1", "C", 10, 12)
    assert exc.value.status == 404
    assert exc.value.code == "unknown_room"


def test_invalid_interval_reversed():
    s = make_service()
    with pytest.raises(BookingError) as exc:
        s.create("b1", "A", 12, 10)
    assert exc.value.status == 422
    assert exc.value.code == "invalid_interval"


def test_invalid_interval_zero_length():
    s = make_service()
    with pytest.raises(BookingError) as exc:
        s.create("b1", "A", 10, 10)
    assert exc.value.code == "invalid_interval"


def test_invalid_interval_out_of_range():
    s = make_service()
    with pytest.raises(BookingError) as exc:
        s.create("b1", "A", -1, 12)
    assert exc.value.code == "invalid_interval"
    with pytest.raises(BookingError) as exc:
        s.create("b2", "A", 10, 25)
    assert exc.value.code == "invalid_interval"


def test_overlap():
    s = make_service()
    s.create("b1", "A", 10, 12)
    with pytest.raises(BookingError) as exc:
        s.create("b2", "A", 11, 12)
    assert exc.value.status == 409
    assert exc.value.code == "overlap"


def test_adjacent_intervals_ok():
    s = make_service()
    s.create("b1", "A", 10, 12)
    s.create("b2", "A", 12, 13)
    assert s.active_ids() == ["b1", "b2"]


def test_different_rooms_ok():
    s = make_service()
    s.create("b1", "A", 10, 12)
    s.create("b2", "B", 10, 12)
    assert s.active_ids() == ["b1", "b2"]


def test_cancel_success():
    s = make_service()
    s.create("b1", "A", 10, 12)
    s.cancel("b1")
    assert s.active_ids() == []


def test_cancel_not_active():
    s = make_service()
    with pytest.raises(BookingError) as exc:
        s.cancel("nope")
    assert exc.value.status == 404
    assert exc.value.code == "not_active"


def test_cancel_then_reuse_room_new_id():
    s = make_service()
    s.create("b1", "A", 10, 12)
    s.cancel("b1")
    s.create("b2", "A", 10, 12)
    assert s.active_ids() == ["b2"]


def test_id_stays_used_after_cancel():
    s = make_service()
    s.create("b1", "A", 10, 12)
    s.cancel("b1")
    with pytest.raises(BookingError) as exc:
        s.create("b1", "A", 10, 12)
    assert exc.value.code == "duplicate_id"


def test_rejected_booking_keeps_id_free():
    s = make_service()
    with pytest.raises(BookingError):
        s.create("b1", "C", 10, 12)
    s.create("b1", "A", 10, 12)
    assert s.active_ids() == ["b1"]