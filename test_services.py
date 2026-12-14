from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

from fuel import services

START = datetime(2026, 12, 1, tzinfo=timezone.utc)


def make_readings(levels, minutes_apart=60):
    return [
        SimpleNamespace(
            recorded_at=START + timedelta(minutes=i * minutes_apart),
            level_litres=Decimal(str(level)),
        )
        for i, level in enumerate(levels)
    ]


def test_consumption_ignores_refills():
    readings = make_readings([100, 90, 80, 200, 190])
    consumed, refills = services.calculate_consumption(readings)
    assert consumed == Decimal("30")
    assert refills == 1


def test_sudden_drop_is_flagged():
    readings = make_readings([200, 195, 140, 135])
    drops = services.detect_sudden_drops(readings, Decimal("200"))
    assert len(drops) == 1
    assert drops[0]["litres"] == "55"


def test_slow_drop_is_not_flagged():
    readings = make_readings([200, 150], minutes_apart=300)
    assert services.detect_sudden_drops(readings, Decimal("200")) == []


def test_low_fuel_threshold():
    low, _ = services.is_low_fuel(Decimal("39"), Decimal("200"), 20)
    ok, _ = services.is_low_fuel(Decimal("40"), Decimal("200"), 20)
    assert low is True
    assert ok is False
