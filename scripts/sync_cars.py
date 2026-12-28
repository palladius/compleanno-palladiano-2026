# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "python-dotenv"
# ]
# ///
"""Sincronizzazione Read-Only del foglio condiviso Macchine → sito pubblico (anonimizzato).

Fonte modificabile condivisa: Google Sheet `MACCHINE_SHEET_ID`
(default: `1jr_2bvt4lvjW5qdLK1gQ7v4n_Meraqy3Hl1ZLJ8E15U`, tab `Sheet1` + tab `Anonimizzazione`).

Output generati:
  - `private/macchine_full.csv` (gitignored: dati grezzi non anonimizzati)
  - `src/data/macchine.csv` (pubblico, anonimizzato)
  - `src/data/cars.json` (pubblico, anonimizzato, usato da `src/pages/map.astro`)

Regole di anonimizzazione:
  1. Applica prima la tabella esatta dal tab `Anonimizzazione` (chiavi più lunghe prima),
     es. `Luca Ferroni` -> `Luca Fe.`, `Luca Fregoso` -> `Luca Fr.`,
     `Victoria Moser` / `Vittoria Moser` / `Victoria Anreiter` -> `Vicky`.
  2. Auto-disambigua eventuali `Nome Cognome` non mappati con `abbreviate_names_unique()`
     (es. `Valentina Ferrari` -> `Valentina F.`).
  3. Rimuove/sostituisce eventuali cognomi isolati residui (es. `Famiglia Pizzorni` -> `Famiglia Paolo P.`).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

from crunch_csv import abbreviate_names_unique, resolve_location

DEFAULT_MACCHINE_SHEET_ID = "1jr_2bvt4lvjW5qdLK1gQ7v4n_Meraqy3Hl1ZLJ8E15U"
SHEET_ID = os.getenv("MACCHINE_SHEET_ID", DEFAULT_MACCHINE_SHEET_ID)
CARS_TAB = os.getenv("MACCHINE_TAB", "Sheet1")
ANON_TAB = os.getenv("MACCHINE_ANON_TAB", "Anonimizzazione")
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit"

PRIVATE_CSV = Path("private/macchine_full.csv")
PRIVATE_ANON_CSV = Path("private/macchine_anonimizzazione.csv")
PUBLIC_CSV = Path("src/data/macchine.csv")
PUBLIC_JSON = Path("src/data/cars.json")

HEADERS = [
    "Auto",
    "Guidatore",
    "Partenza (Da dove)",
    "Destinazione",
    "Stato",
    "Capienza Totale",
    "Posti Occupati",
    "Posti Liberi",
    "Note / Passeggeri",
]

VENUE = {
    "name": "Albergo Ristorante Ai Dossi",
    "location": "Argenta (FE)",
    "coordinates": [44.5876103, 11.9251564],
    "address": "Via 8 Settembre 1944, 28 – 44011 Argenta (FE)",
    "maps_url": (
        "https://www.google.com/maps/place/Ai+Dossi+Ristorante+Albergo/"
        "@44.5876103,11.9251564,17z/data=!4m6!3m5!1s0x477e114004cd3f2f:"
        "0xc1734f9bdd22ff6e!8m2!3d44.5876103!4d11.9251564!16s%2Fg%2F119wmhxcn"
    ),
}

HUB_META: dict[str, dict] = {
    "Svizzera": {
        "id": "zurigo-swiss",
        "city": "Svizzera (Lugano/Zurigo)",
        "region": "Svizzera 🇨🇭",
        "coordinates": [46.0037, 8.9511],
        "emoji": "🇨🇭",
    },
    "Vienna": {
        "id": "vienna-at",
        "city": "Vienna",
        "region": "Austria 🇦🇹",
        "coordinates": [48.2082, 16.3738],
        "emoji": "🇦🇹",
    },
    "Milano": {
        "id": "milano-lombardia",
        "city": "Milano",
        "region": "Lombardia",
        "coordinates": [45.4642, 9.19],
        "emoji": "🚗",
    },
    "Torino": {
        "id": "torino-sabaudo",
        "city": "Torino",
        "region": "Piemonte",
        "coordinates": [45.0703, 7.6869],
        "emoji": "💨",
    },
    "Bologna": {
        "id": "bologna-emilia",
        "city": "Bologna",
        "region": "Emilia-Romagna",
        "coordinates": [44.4949, 11.3426],
        "emoji": "🎤",
    },
    "Rimini": {
        "id": "rimini-riviera",
        "city": "Rimini",
        "region": "Emilia-Romagna 🏖️",
        "coordinates": [44.0594, 12.5683],
        "emoji": "🏖️",
    },
    "Fabriano": {
        "id": "fabriano-marche",
        "city": "Fabriano (AN)",
        "region": "Marche",
        "coordinates": [43.3383, 12.9056],
        "emoji": "🚗",
    },
    "Perugia": {
        "id": "perugia-umbria",
        "city": "Perugia",
        "region": "Umbria",
        "coordinates": [43.1107, 12.3908],
        "emoji": "🚗",
    },
    "Verona": {
        "id": "verona-veneto",
        "city": "Verona",
        "region": "Veneto",
        "coordinates": [45.4384, 10.9916],
        "emoji": "🚗",
    },
    "Parma": {
        "id": "parma-emilia",
        "city": "Parma / Piacenza",
        "region": "Emilia-Romagna",
        "coordinates": [44.8015, 10.3279],
        "emoji": "🚗",
    },
    "La Spezia": {
        "id": "laspezia-liguria",
        "city": "La Spezia",
        "region": "Liguria",
        "coordinates": [44.1025, 9.8241],
        "emoji": "🚗",
    },
    "Campobasso": {
        "id": "campobasso-molise",
        "city": "Campobasso",
        "region": "Molise",
        "coordinates": [41.5603, 14.6627],
        "emoji": "🚗",
    },
}

# Parole italiane comuni / toponimi che non vanno MAI trattati come "Nome Cognome" da abbreviare
NON_NAME_WORDS = {
    "auto", "express", "shuttle", "grifone", "carovana", "karaoke", "riviera", "bauscia",
    "ai", "dossi", "filo", "argenta", "conselice", "ferrara", "ravenna", "bologna",
    "milano", "torino", "rimini", "san", "marino", "perugia", "fabriano", "vienna",
    "austria", "svizzera", "zurigo", "oberbuchsiten", "fano", "modena", "raiano",
    "famiglia", "palladiana", "via", "emilia", "appennini", "umbri", "marche",
    "cioccolato", "svizzero", "specialità", "locali", "microfoni", "caldi", "forse",
    "confermata", "confermato", "confermate", "partenza", "ritorno", "arrivo", "doccia",
    "relax", "treno", "macchina", "persone", "persona", "posti", "liberi", "libero",
    "lungo", "direttrice", "potrebbe", "scroccare", "circa", "ore", "pieno", "lord",
    "da", "di", "del", "della", "dei", "degli", "in", "con", "per", "che", "all",
    "alle", "al", "lo", "la", "il", "un", "una", "su", "si", "no", "e", "o", "a",
    "campobasso", "molise", "pomeriggio", "cane", "andata", "piena", "spezia", "arrivati",
}

DEFAULT_ANON_MAP: dict[str, str] = {
    "Luca Ferroni": "Luca Fe.",
    "Luca Fregoso": "Luca Fr.",
    "Victoria Moser": "Vicky",
    "Vittoria Moser": "Vicky",
    "Victoria Anreiter": "Vicky",
}

# Regex per trovare candidate coppie "Nome Cognome" non ancora mappate nel foglio
_TWO_WORD_NAME_RE = re.compile(r"\b([A-ZÀ-ÖØ-Ý][a-zà-öø-ÿ]{2,})\s+([A-ZÀ-ÖØ-Ý][a-zà-öø-ÿ]{2,})\b")


def fetch_sheet_values(sheet_id: str, tab: str, cell_range: str = "A1:Z200") -> list[list[str]]:
    """Legge valori da Google Sheets usando `gsheets readonly read --json`."""
    cmd = ["gsheets", "readonly", "read", sheet_id, f"{tab}!{cell_range}", "--json"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"gsheets failed ({proc.returncode}): {proc.stderr or proc.stdout}")
    payload = json.loads(proc.stdout)
    if isinstance(payload, list):
        return [[str(c) for c in row] for row in payload]
    if isinstance(payload, dict):
        for key in ("values", "rows", "data"):
            if key in payload and isinstance(payload[key], list):
                return [[str(c) for c in row] for row in payload[key]]
    raise ValueError(f"Unexpected gsheets JSON payload for {tab}: {type(payload).__name__}")


def rows_to_dicts(values: list[list[str]]) -> list[dict[str, str]]:
    if not values:
        return []
    header = [h.strip() for h in values[0]]
    out: list[dict[str, str]] = []
    for row in values[1:]:
        if not any(str(c).strip() for c in row):
            continue
        padded = row + [""] * max(0, len(header) - len(row))
        out.append({header[i]: str(padded[i]).strip() for i in range(len(header)) if header[i]})
    return out


def parse_anon_map(values: list[list[str]]) -> dict[str, str]:
    """Estrae {Nome Completo: Nome Pubblico} dal tab `Anonimizzazione`."""
    mapping = dict(DEFAULT_ANON_MAP)
    for row in rows_to_dicts(values):
        full = row.get("Nome Completo", "").strip()
        pub = row.get("Nome Pubblico", "").strip()
        if full and pub:
            mapping[full] = pub
    return mapping


def build_surname_replacements(mapping: dict[str, str]) -> dict[str, str]:
    """Costruisce sostituzioni di sicurezza per cognomi isolati (es. `Pizzorni` -> `Paolo P.`)."""
    replacements: dict[str, str] = {}
    for full, pub in mapping.items():
        parts = full.split()
        if len(parts) >= 2:
            surname = " ".join(parts[1:])
            if len(surname) >= 4 and surname.lower() not in NON_NAME_WORDS:
                replacements[surname] = pub
            # Anche singolo ultimo token se >= 5 char (es. "Angeli" escluso se ambiguo, "Pizzorni" ok)
            last = parts[-1]
            if len(parts) == 2 and len(last) >= 5 and last.lower() not in NON_NAME_WORDS:
                replacements[last] = pub
    return replacements


def _looks_like_person_pair(first: str, second: str) -> bool:
    if first.lower() in NON_NAME_WORDS or second.lower() in NON_NAME_WORDS:
        return False
    return True


def collect_unmapped_names(texts: list[str], mapping: dict[str, str]) -> dict[str, str]:
    """Trova coppie 'Nome Cognome' non coperte dal tab e le auto-abbrevia in modo univoco."""
    mapped_lower = {k.lower() for k in mapping}
    # Rimuovi prima le occorrenze già mappate così non generano falsi positivi parziali
    sorted_keys = sorted(mapping.keys(), key=len, reverse=True)
    candidates: list[str] = []
    for text in texts:
        scrubbed = str(text or "")
        for key in sorted_keys:
            scrubbed = re.sub(rf"(?<!\w){re.escape(key)}(?!\w)", " ", scrubbed, flags=re.IGNORECASE)
        for m in _TWO_WORD_NAME_RE.finditer(scrubbed):
            first, second = m.group(1), m.group(2)
            pair = f"{first} {second}"
            if pair.lower() not in mapped_lower and _looks_like_person_pair(first, second):
                candidates.append(pair)
    if not candidates:
        return {}
    abbr_by_key = abbreviate_names_unique(candidates)
    auto_map: dict[str, str] = {}
    for pair in candidates:
        key = " ".join(pair.split()).lower()
        if key in abbr_by_key:
            auto_map[pair] = abbr_by_key[key]
    return auto_map


def anonymize_text(
    text: str,
    mapping: dict[str, str],
    auto_map: dict[str, str] | None = None,
) -> str:
    """Anonimizza nomi completi (tab + auto-disambiguazione `Nome C.`) e cognomi isolati."""
    out = str(text or "").strip()
    if not out:
        return ""

    effective = dict(auto_map or {})
    if auto_map is None:
        effective.update(collect_unmapped_names([out], mapping))
    effective.update(mapping)

    # 1. Sostituzioni esatte ordinate per lunghezza decrescente
    for full in sorted(effective.keys(), key=len, reverse=True):
        pub = effective[full]
        out = re.sub(rf"(?<!\w){re.escape(full)}(?!\w)", pub, out, flags=re.IGNORECASE)

    # 2. Scrubbing di eventuali cognomi isolati residui presenti nel mapping
    surname_map = build_surname_replacements(mapping)
    for surname in sorted(surname_map.keys(), key=len, reverse=True):
        out = re.sub(rf"(?<!\w){re.escape(surname)}(?!\w)", surname_map[surname], out, flags=re.IGNORECASE)

    # 3. Pulizia spazi doppi / punteggiatura
    out = re.sub(r"\s{2,}", " ", out).strip()
    return out


def short_origin(raw_origin: str) -> str:
    o = raw_origin.strip()
    ol = o.lower()
    if "oberbuchsiten" in ol:
        return "Oberbuchsiten (CH)"
    if "zurigo" in ol and "fano" in ol:
        return "Zurigo / Fano"
    if "zurigo" in ol:
        return "Zurigo"
    if "rimini" in ol:
        return "Rimini"
    if "fabriano" in ol:
        return "Fabriano"
    if "vienna" in ol:
        return "Vienna"
    if "bologna" in ol:
        return "Bologna"
    if "milano" in ol:
        return "Milano"
    if "torino" in ol:
        return "Torino"
    if "perugia" in ol:
        return "Perugia"
    if "villafranca" in ol or "verona" in ol or "(vr)" in ol:
        return "Villafranca (VR)"
    if "la spezia" in ol or "spezia" in ol:
        return "La Spezia"
    if "campobasso" in ol:
        return "Campobasso"
    if "parma" in ol or "piacenza" in ol:
        return "Torino / Parma" if "torino" in ol else "Parma"
    # Togli eventuali parentesi finali
    return re.sub(r"\s*\([^)]*\)\s*$", "", o).strip() or o


def resolve_hub(raw_origin: str) -> tuple[str, dict]:
    ol = raw_origin.lower()
    if any(k in ol for k in ("svizzera", "zurigo", "zurich", "oberbuchsiten", "lugano", "ch")):
        return "Svizzera", HUB_META["Svizzera"]
    if "vienna" in ol or "austria" in ol:
        return "Vienna", HUB_META["Vienna"]
    if "fabriano" in ol or "marche" in ol or "(an)" in ol:
        return "Fabriano", HUB_META["Fabriano"]
    if "milano" in ol:
        return "Milano", HUB_META["Milano"]
    if "torino" in ol:
        return "Torino", HUB_META["Torino"]
    if "bologna" in ol:
        return "Bologna", HUB_META["Bologna"]
    if "rimini" in ol or "san marino" in ol:
        return "Rimini", HUB_META["Rimini"]
    if "perugia" in ol:
        return "Perugia", HUB_META["Perugia"]
    if "villafranca" in ol or "verona" in ol or "(vr)" in ol:
        return "Verona", HUB_META["Verona"]
    if "la spezia" in ol or "spezia" in ol:
        return "La Spezia", HUB_META["La Spezia"]
    if "campobasso" in ol:
        return "Campobasso", HUB_META["Campobasso"]
    if "parma" in ol or "piacenza" in ol:
        return "Parma", HUB_META["Parma"]
    loc, coords = resolve_location(raw_origin)
    return loc or raw_origin, {
        "id": re.sub(r"[^a-z0-9]+", "-", (loc or raw_origin).lower()).strip("-") or "hub",
        "city": loc or raw_origin,
        "region": loc or raw_origin,
        "coordinates": coords or [44.4949, 11.3426],
        "emoji": "🚗",
    }


def _parse_int(val: str, default: int = 0) -> int:
    m = re.search(r"\d+", str(val or ""))
    return int(m.group(0)) if m else default


def _is_confirmed(status: str) -> bool:
    s = status.strip().lower()
    return "conferm" in s or "sicur" in s or s in ("si", "sì", "ok", "yes")


def _free_label(free_seats: int) -> str:
    if free_seats <= 0:
        return "pieno"
    return "1 libero" if free_seats == 1 else f"{free_seats} liberi"


def save_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def build_outputs(
    car_rows: list[dict[str, str]],
    anon_map: dict[str, str],
) -> tuple[list[dict[str, str]], dict]:
    """Trasforma le righe grezze in (macchine_csv_rows, cars_json_dict) completamente anonimizzati."""
    all_texts: list[str] = []
    for row in car_rows:
        all_texts.extend([row.get("Guidatore", ""), row.get("Note / Passeggeri", "")])
    auto_map = collect_unmapped_names(all_texts, anon_map)

    public_rows: list[dict[str, str]] = []
    grouped: dict[str, list[dict]] = defaultdict(list)
    hub_meta_map: dict[str, dict] = {}
    confirmed_total = 0
    maybe_total = 0

    for row in car_rows:
        raw_driver = row.get("Guidatore", "").strip()
        raw_origin = row.get("Partenza (Da dove)", "").strip()
        raw_status = row.get("Stato", "In Forse").strip()
        # Salta righe incomplete (senza guidatore) o esplicitamente annullate / "non viene"
        if not raw_driver:
            continue
        if any(k in raw_status.lower() for k in ("annullat", "cancellat", "non viene")):
            continue

        raw_dest = row.get("Destinazione", "Ai Dossi (Argenta, FE)").strip()
        if "conselice" in raw_dest.lower():
            raw_dest = "Ai Dossi (Argenta, FE)"
        confirmed = _is_confirmed(raw_status)
        if confirmed:
            confirmed_total += 1
        else:
            maybe_total += 1

        cap = _parse_int(row.get("Capienza Totale", "5"), 5)
        occ = _parse_int(row.get("Posti Occupati", "0"), 0)
        free_raw = row.get("Posti Liberi", "").strip()
        free = _parse_int(free_raw, max(0, cap - occ)) if free_raw != "" else max(0, cap - occ)

        driver = anonymize_text(raw_driver, anon_map, auto_map)
        origin_s = short_origin(raw_origin)
        car_name = f"{origin_s} · {driver} · {_free_label(free)}"
        note = anonymize_text(row.get("Note / Passeggeri", ""), anon_map, auto_map)
        status_label = "Confermata" if confirmed else "In Forse"

        public_rows.append(
            {
                "Auto": car_name,
                "Guidatore": driver,
                "Partenza (Da dove)": raw_origin,
                "Destinazione": raw_dest,
                "Stato": status_label,
                "Capienza Totale": str(cap),
                "Posti Occupati": str(occ),
                "Posti Liberi": str(free),
                "Note / Passeggeri": note,
            }
        )

        hub_key, meta = resolve_hub(raw_origin)
        hub_meta_map[hub_key] = meta
        status_emoji = "🟢" if confirmed else "🟡"
        grouped[hub_key].append(
            {
                "name": car_name,
                "driver": driver,
                "origin": origin_s,
                "origin_full": raw_origin,
                "status": "confirmed" if confirmed else "maybe",
                "tag": f"{status_emoji} {status_label} · {occ}/{cap}",
                "capacity": cap,
                "occupied": occ,
                "free_seats": free,
                "seats_estimate": f"{occ}/{cap} ({_free_label(free)})",
                "note_it": note,
                "note_en": note,
            }
        )

    rides: list[dict] = []
    for hub_key, cars in grouped.items():
        meta = hub_meta_map[hub_key]
        any_conf = any(c["status"] == "confirmed" for c in cars)
        n_cars = len(cars)
        n_people = sum(c["occupied"] for c in cars)
        n_free = sum(c["free_seats"] for c in cars)
        n_conf = sum(1 for c in cars if c["status"] == "confirmed")
        drivers_joined = ", ".join(dict.fromkeys(c["driver"] for c in cars))
        color = "green" if any_conf else "yellow"
        status_emoji = "🟢" if any_conf else "🟡"
        if any_conf and n_conf < n_cars:
            status_it = f"{n_conf} confermata / {n_cars - n_conf} in forse ({n_people} pax, {n_free} liberi)"
            status_en = f"{n_conf} confirmed / {n_cars - n_conf} maybe ({n_people} pax, {n_free} free)"
        elif any_conf:
            status_it = f"Confermata ({n_people} pax, {n_free} liberi)"
            status_en = f"Confirmed ({n_people} pax, {n_free} free)"
        else:
            status_it = f"In forse ({n_people} pax, {n_free} liberi)"
            status_en = f"Maybe ({n_people} pax, {n_free} free)"

        details_it = " · ".join(f"{c['driver']} ({c['occupied']}/{c['capacity']})" for c in cars)
        rides.append(
            {
                "id": meta["id"],
                "city": meta["city"],
                "region": meta["region"],
                "coordinates": meta["coordinates"],
                "cars_count": n_cars,
                "people_count": n_people,
                "free_seats_count": n_free,
                "status": "confirmed" if any_conf else "maybe",
                "status_label_it": status_it,
                "status_label_en": status_en,
                "color": color,
                "driver_or_group": drivers_joined,
                "hover_text": f"{meta['city']}: {n_cars} auto ({n_people} pax, {n_free} liberi) {status_emoji}{meta['emoji']}",
                "hover_text_en": f"{meta['city']}: {n_cars} cars ({n_people} pax, {n_free} free) {status_emoji}{meta['emoji']}",
                "details_it": details_it,
                "details_en": details_it,
                "cars": cars,
            }
        )

    total_cars = confirmed_total + maybe_total
    cars_json = {
        "updated_at": dt.date.today().isoformat(),
        "sheet_url": SHEET_URL,
        "venue": VENUE,
        "summary": {
            "total_cars": total_cars,
            "confirmed_cars": confirmed_total,
            "maybe_cars": maybe_total,
            "cities_count": len(rides),
            "total_occupied": sum(r["people_count"] for r in rides),
            "total_free_seats": sum(r["free_seats_count"] for r in rides),
        },
        "rides": rides,
    }
    return public_rows, cars_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync condiviso Macchine -> src/data/{macchine.csv,cars.json} (anonimizzato)")
    parser.add_argument("--offline", action="store_true", help="Usa private/macchine_full.csv senza interrogare Google Sheets")
    args = parser.parse_args()

    if args.offline:
        if not PRIVATE_CSV.exists():
            print(f"Error: {PRIVATE_CSV} not found for --offline mode.", file=sys.stderr)
            return 1
        with PRIVATE_CSV.open("r", encoding="utf-8", newline="") as f:
            raw_values = list(csv.reader(f))
        anon_values: list[list[str]] = []
        if PRIVATE_ANON_CSV.exists():
            with PRIVATE_ANON_CSV.open("r", encoding="utf-8", newline="") as f:
                anon_values = list(csv.reader(f))
    else:
        print(f"Fetching cars sheet {SHEET_ID} ({CARS_TAB}, {ANON_TAB})...")
        raw_values = fetch_sheet_values(SHEET_ID, CARS_TAB)
        try:
            anon_values = fetch_sheet_values(SHEET_ID, ANON_TAB)
        except Exception as e:
            print(f"Warning: could not fetch {ANON_TAB} tab ({e}); using defaults.", file=sys.stderr)
            anon_values = []
        if raw_values:
            save_csv(PRIVATE_CSV, raw_values[0], raw_values[1:])
        if anon_values:
            save_csv(PRIVATE_ANON_CSV, anon_values[0], anon_values[1:])

    car_rows = rows_to_dicts(raw_values)
    anon_map = parse_anon_map(anon_values)
    public_rows, cars_json = build_outputs(car_rows, anon_map)

    PUBLIC_CSV.parent.mkdir(parents=True, exist_ok=True)
    with PUBLIC_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(public_rows)

    PUBLIC_JSON.write_text(json.dumps(cars_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    s = cars_json["summary"]
    print(
        f"✅ Synced {s['total_cars']} cars ({s['confirmed_cars']} confirmed, {s['maybe_cars']} maybe) "
        f"across {s['cities_count']} hubs · {s['total_occupied']} occupied / {s['total_free_seats']} free seats "
        f"(anon rules: {len(anon_map)})"
    )
    print(f"   → {PUBLIC_CSV}")
    print(f"   → {PUBLIC_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
