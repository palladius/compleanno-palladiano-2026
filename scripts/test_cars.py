"""Test sui dati delle auto (src/data/cars.json + src/data/macchine.csv): nomi utili, zero slop, zero cognomi."""

import csv
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
CARS_JSON = REPO / "src/data/cars.json"
MACCHINE_CSV = REPO / "src/data/macchine.csv"

SLOP_WORDS = ["Express", "Shuttle", "Grifone", "Carovana Karaoke"]
FULL_SURNAMES = ["Carlesso", "Pizzorni", "Patrignani", "Degli Angeli", "Tacchini", "Marchigiani",
                 "Guernelli", "Bullini", "Mattei", "Verrecchia", "Besana"]
# "Zurigo · Riccardo C. · 1 libero"  |  "Torino · Dario V. · pieno"
NAME_RE = re.compile(r"^[^·]+ · [^·]+ · (\d+ liber[oi]|pieno)$")


def _cars():
    data = json.loads(CARS_JSON.read_text(encoding="utf-8"))
    return [car for ride in data["rides"] for car in ride["cars"]]


def _rows():
    with MACCHINE_CSV.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize("car", _cars(), ids=lambda c: c["name"])
def test_car_name_is_origin_driver_free_seats(car):
    assert not re.match(r"^Auto \d+ -", car["name"]), "niente prefisso 'Auto N -'"
    assert NAME_RE.match(car["name"]), f"formato atteso 'Partenza · Autista · N liberi': {car['name']!r}"
    assert car["driver"].split()[0] in car["name"]


@pytest.mark.parametrize("car", _cars(), ids=lambda c: c["name"])
def test_car_name_has_no_slop(car):
    for word in SLOP_WORDS:
        assert word not in car["name"]


def test_public_car_files_do_not_leak_full_surnames():
    text = CARS_JSON.read_text(encoding="utf-8") + MACCHINE_CSV.read_text(encoding="utf-8")
    leaked = [s for s in FULL_SURNAMES if s in text]
    assert leaked == [], f"cognomi interi nel pubblico: {leaked}"


def test_macchine_csv_matches_cars_json_names():
    assert {r["Auto"] for r in _rows()} == {c["name"] for c in _cars()}


@pytest.mark.parametrize("row", _rows(), ids=lambda r: r["Auto"])
def test_free_seats_in_name_match_csv(row):
    liberi = int(row["Posti Liberi"])
    expected = "pieno" if liberi == 0 else f"{liberi} liber{'o' if liberi == 1 else 'i'}"
    assert row["Auto"].endswith(expected)
