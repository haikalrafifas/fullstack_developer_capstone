"""Seed Django CarMake / CarModel tables from the dealership inventory data."""

import json
from pathlib import Path

from .models import CarMake, CarModel

INVENTORY_FILE = (
    Path(__file__).resolve().parent.parent / "database" / "data" / "car_records.json"
)

MAKE_DESCRIPTIONS = {
    "Audi": "German luxury vehicles known for quattro all-wheel drive and premium engineering.",
    "BMW": "German performance sedans and SUVs focused on driving dynamics.",
    "Ford": "American automobiles ranging from everyday sedans to rugged trucks and SUVs.",
    "Kia": "South Korean vehicles offering modern design, technology, and long-term warranties.",
    "Toyota": "Japanese vehicles recognized for reliability, efficiency, and resale value.",
}


def initiate():
    """Populate car makes and models once; safe to call repeatedly."""
    if CarMake.objects.exists():
        return

    with INVENTORY_FILE.open(encoding="utf-8") as handle:
        records = json.load(handle)["cars"]

    make_names = sorted({record["make"] for record in records})
    makes = {
        make.name: make
        for make in CarMake.objects.bulk_create(
            [
                CarMake(
                    name=name,
                    description=MAKE_DESCRIPTIONS.get(
                        name, f"{name} vehicles available at our dealerships."
                    ),
                )
                for name in make_names
            ]
        )
    }

    seen = set()
    car_models = []
    for record in records:
        key = (record["make"], record["model"])
        if key in seen:
            continue
        seen.add(key)
        car_models.append(
            CarModel(
                car_make=makes[record["make"]],
                name=record["model"],
                type=record.get("bodyType") or CarModel.SEDAN,
                year=min(max(int(record.get("year", 2020)), 2015), 2023),
            )
        )
    CarModel.objects.bulk_create(car_models, ignore_conflicts=True)
