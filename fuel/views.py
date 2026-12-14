from decimal import Decimal

from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from equipment.models import Generator
from fuel.models import FuelReading


def generator_report(request, generator_id):
    generator = get_object_or_404(Generator, pk=generator_id)
    readings = list(
        FuelReading.objects.filter(generator=generator).order_by("recorded_at")
    )

    if not readings:
        return JsonResponse({"generator": generator.name, "readings": 0})

    # work out how much fuel was burned (ignore refills)
    consumed = Decimal("0")
    refills = 0
    for i in range(1, len(readings)):
        diff = readings[i - 1].level_litres - readings[i].level_litres
        if diff > 0:
            consumed += diff
        elif diff < 0:
            refills += 1

    # flag sudden drops: more than 15% of the tank lost within an hour
    sudden_drops = []
    for i in range(1, len(readings)):
        prev = readings[i - 1]
        curr = readings[i]
        hours = (curr.recorded_at - prev.recorded_at).total_seconds() / 3600
        drop = prev.level_litres - curr.level_litres
        if hours <= 1 and drop > generator.tank_capacity_litres * Decimal("0.15"):
            sudden_drops.append(
                {"at": curr.recorded_at.isoformat(), "litres": str(drop)}
            )

    # low fuel check
    current = readings[-1].level_litres
    percent = current / generator.tank_capacity_litres * 100
    low_fuel = percent < generator.low_fuel_threshold_pct

    return JsonResponse(
        {
            "generator": generator.name,
            "site": generator.site.name,
            "readings": len(readings),
            "current_litres": str(current),
            "current_percent": round(float(percent), 1),
            "low_fuel": low_fuel,
            "consumed_litres": str(consumed),
            "refills": refills,
            "sudden_drops": sudden_drops,
        }
    )
