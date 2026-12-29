import pytest
from crunch_csv import crunch_data, normalize_city, resolve_location, load_mappings, abbreviate_name, abbreviate_names_unique, build_guests_data, reconcile_cars

def test_load_mappings_fallback():
    mappings = load_mappings("non_existent_file.csv")
    assert len(mappings) > 0
    # Verifica che pattern più specifici siano ordinati prima
    assert any(m["pattern"] == "castel guelfo" for m in mappings)

def test_resolve_location():
    loc, coords = resolve_location("Zurigo")
    assert loc == "Svizzera"
    assert coords == [46.0037, 8.9511]

    loc, coords = resolve_location("San marino RSM")
    assert loc == "Rimini"
    assert coords == [44.0594, 12.5683]

    loc, coords = resolve_location("silver town ")
    assert loc == "Ferrara"
    assert coords == [44.8381, 11.6198]

    loc, coords = resolve_location("Posto Sconosciuto")
    assert loc == "Posto Sconosciuto"
    assert coords is None

def test_normalize_city():
    mappings = [
        {"pattern": "castel guelfo", "location": "Bologna", "lat": 44.4949, "lng": 11.3426},
        {"pattern": "bologna", "location": "Bologna", "lat": 44.4949, "lng": 11.3426},
        {"pattern": "zurigo", "location": "Svizzera", "lat": 47.3769, "lng": 8.5417},
        {"pattern": "san marino", "location": "Rimini", "lat": 44.0594, "lng": 12.5683},
        {"pattern": "argenta", "location": "Ferrara", "lat": 44.8381, "lng": 11.6198},
    ]
    assert normalize_city("Castel guelfo di bologna", mappings) == "Bologna"
    assert normalize_city("Bologna ", mappings) == "Bologna"
    assert normalize_city("Oberbuchsiten, CH", [{"pattern": "ch", "location": "Svizzera"}]) == "Svizzera"
    assert normalize_city("San marino RSM", mappings) == "Rimini"
    assert normalize_city("Posto Sconosciuto", mappings) == "Posto Sconosciuto"
    assert normalize_city("", mappings) == ""

def test_crunch_data_empty():
    rows = []
    data = crunch_data(rows)
    assert data["respondents"] == 0
    assert data["confirmed"] == 0
    assert data["maybe"] == 0
    assert data["need_accomodation"] == 0
    assert data["rompicoglioni"] == 0
    assert data["cities"] == {}

def test_crunch_data_location_aggregation():
    rows = [
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Sì",
            "Quante persone sarete in totale (tu + accompagnatori)?": "4",
            "Da dove vieni/viaggi?": "Zurigo"
        },
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Sì",
            "Quante persone sarete in totale (tu + accompagnatori)?": "3",
            "Da dove vieni/viaggi?": "Oberbuchsiten, CH"
        },
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Sì",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1",
            "Da dove vieni/viaggi?": "Bologna"
        },
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Sì",
            "Quante persone sarete in totale (tu + accompagnatori)?": "2",
            "Da dove vieni/viaggi?": "Castel guelfo di bologna"
        },
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Forse",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1",
            "Da dove vieni/viaggi?": "San marino RSM"
        }
    ]
    data = crunch_data(rows)
    # Svizzera (2 risposte) e Bologna (2 risposte) superano la soglia > 1
    assert data["cities"].get("Svizzera") == 2
    assert data["cities"].get("Bologna") == 2
    # San Marino è Rimini (1 risposta sola, quindi non appare in cities > 1)
    assert "Rimini" not in data["cities"]

def test_crunch_data_dietary_restrictions():
    rows = [
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Sì",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1",
            "Servono posti letto? Se si', quanti?": "1",
            "Intolleranze alimentari, allergie o diete particolari": "Vegano"
        },
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Sì",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1",
            "Servono posti letto? Se si', quanti?": "1 letto per favore",
            "Intolleranze alimentari, allergie o diete particolari": "Celiaco"
        },
        {
            "Ci sarai martedi 29 Dicembre 2026?": "Forse",
            "Quante persone sarete in totale (tu + accompagnatori)?": "2",
            "Servono posti letto? Se si', quanti?": "2",
            "Intolleranze alimentari, allergie o diete particolari": "Allergia alle arachidi"
        }
    ]
    data = crunch_data(rows)
    assert data["confirmed"] == 2
    assert data["maybe"] == 2
    assert data["confirmed_beds"] == 2
    assert data["maybe_beds"] == 2
    assert data["need_accomodation"] == 4
    assert data["rompicoglioni"] == 3
    assert data["dietary_breakdown"]["vegani"] == 1
    assert data["dietary_breakdown"]["celiaci"] == 1
    assert data["dietary_breakdown"]["altro"] == 1


def test_abbreviate_name_privacy():
    assert abbreviate_name("Riccardo Carlesso") == "Riccardo C."
    assert abbreviate_name("Stefano Gialli") == "Stefano G."
    assert abbreviate_name("Emiliano Della Casa") == "Emiliano D. C."
    assert abbreviate_name("Andrea Degli Angeli") == "Andrea D. A."
    assert abbreviate_name("Sofia Rossi 10") == "Sofia R."
    assert abbreviate_name("") == ""


def test_build_guests_data_privacy_and_nicknames():
    rows = [
        {
            "Nome e Cognome": "Riccardo Brambilla",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "2 (Io + 1)",
            "Nomi degli eventuali accompagnatori (+1 e/o figli)": "Maria Rossi",
            "Da dove vieni/viaggi?": "Bologna",
        },
        {
            "Nome e Cognome": "Barbara Nava",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "2 (Io + 1)",
            "Nomi degli eventuali accompagnatori (+1 e/o figli)": "Stefano Gialli",
            "Da dove vieni/viaggi?": "",
        },
        {
            "Nome e Cognome": "Maurizio Grandi",
            "Ci sarai martedi 29 Dicembre 2026?": "In forse / Ti confermo piu avanti ⏳",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Nomi degli eventuali accompagnatori (+1 e/o figli)": "",
            "Da dove vieni/viaggi?": "Bologna",
        },
    ]
    res = build_guests_data(rows)
    # Verifica che il +1 della morosa sia anonimizzato come '+1' e non esponga il nome
    riccardo_b = next(g for g in res["confirmed"] if g["name"] == "Riccardo B.")
    assert riccardo_b["plus_ones"] == 1
    assert riccardo_b["plus_label_it"] == "+1"
    assert "Maria" not in str(res)
    assert "Brambilla" not in str(res)

    # Verifica che Stefano G. nel +1 di Barbara N. diventi Stefano G. «Giua'»
    giua = next(g for g in res["confirmed"] if g["name"] == "Stefano G.")
    assert giua["nickname"] == "Giua'"
    assert giua["partner_friend"] == "con Barbara N."

    # Verifica che Maurizio G. in forse abbia il nickname Fraffo e non venga duplicato nei verbali
    fraffo = next(g for g in res["maybe_form"] if g["name"] == "Maurizio G.")
    assert fraffo["nickname"] == "Fraffo"
    assert not any(v["nickname"] == "Fraffo" for v in res["maybe_verbal"])


def test_reconcile_cars_milano_covered():
    guests_data = {
        "confirmed": [
            {"name": "Ludovico B.", "nickname": "", "status": "confirmed", "city": "Milano", "region": "Milano", "party_size": 1},
            {"name": "Emiliano D. C.", "nickname": "", "status": "confirmed", "city": "Modena", "region": "Modena, Mo", "party_size": 1},
        ],
        "maybe_form": [],
    }
    warnings = reconcile_cars(guests_data)
    assert not any("Milano" in w for w in warnings)
    assert any("Modena" in w for w in warnings)


def test_abbreviate_names_unique_disambiguates_luca_fe_and_luca_fr():
    assert abbreviate_name("Luca Ferroni", surname_chars=2) == "Luca Fe."
    assert abbreviate_name("Luca Fregoso", surname_chars=2) == "Luca Fr."
    mapping = abbreviate_names_unique(["Luca Ferroni", "Luca Fregoso", "Fabio Mattei"])
    assert mapping["luca ferroni"] == "Luca Fe."
    assert mapping["luca fregoso"] == "Luca Fr."
    assert mapping["fabio mattei"] == "Fabio M."


def test_build_guests_data_disambiguates_colliding_names():
    rows = [
        {
            "Nome e Cognome": "Luca Ferroni",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Da dove vieni/viaggi?": "Fabriano, IT",
        },
        {
            "Nome e Cognome": "Luca Fregoso",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Da dove vieni/viaggi?": "Milano",
        },
    ]
    res = build_guests_data(rows)
    names = [g["name"] for g in res["confirmed"]]
    assert "Luca Fe." in names
    assert "Luca Fr." in names
    el_fero = next(g for g in res["confirmed"] if g["name"] == "Luca Fe.")
    assert el_fero["nickname"] == "El Fero"


def test_build_guests_data_naser_labs_missilis_and_goliardia_url():
    rows = [
        {
            "Nome e Cognome": "Federico Guernelli",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Da dove vieni/viaggi?": "Bologna",
        },
        {
            "Nome e Cognome": "Massimiliano Guarino",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Da dove vieni/viaggi?": "Bologna",
        },
        {
            "Nome e Cognome": "Carlo Pentimalli",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "2 (Io + 1)",
            "Nomi degli eventuali accompagnatori (+1 e/o figli)": "Rossella Fava",
            "Da dove vieni/viaggi?": "Bologna",
        },
    ]
    res = build_guests_data(rows)
    naser = next(g for g in res["confirmed"] if g["name"] == "Federico G.")
    assert naser["nickname"] == "Naser"
    assert "goliardia" in naser["hashtags"]
    assert naser["goliardia_url"] == "https://www.goliardia.it/utente.php?nomeutente=Naser"
    assert not any(v["nickname"] == "Naser" for v in res["maybe_verbal"])

    max_g = next(g for g in res["confirmed"] if g["name"] == "Massimiliano G.")
    carlo_p = next(g for g in res["confirmed"] if g["name"] == "Carlo P.")
    assert "labs" in max_g["hashtags"]
    assert "labs" in carlo_p["hashtags"]
    assert carlo_p["plus_ones"] == 1

    missilis = next(v for v in res["maybe_verbal"] if v["nickname"] == "Missilis")
    assert missilis["name"] == "Andrea M."
    assert missilis["prob"] == "90%"
    assert missilis["goliardia_url"] == "https://www.goliardia.it/utente.php?nomeutente=Missilis"

    chris_g = next(v for v in res["maybe_verbal"] if v["name"] == "Chris G.")
    assert chris_g["prob"] == "50%"
    assert "dell" in chris_g["hashtags"]
    assert not any(v["nickname"] == "Bicio P." for v in res["maybe_verbal"])

    toffolino = next(v for v in res["maybe_verbal"] if v["nickname"] == "Toffolino")
    assert toffolino["name"] == "Matteo T. + 1"
    assert toffolino["prob"] == "100%"
    assert toffolino["party_size"] == 2

    davide_c = next(v for v in res["maybe_verbal"] if v["nickname"] == "Caipirinha")
    assert davide_c["name"] == "Davide"
    assert davide_c["prob"] == "100%"

    assert "Guernelli" not in str(res)
    assert "Guarino" not in str(res)
    assert "Pentimalli" not in str(res)
    assert "Fava" not in str(res)
    assert "Mosca" not in str(res)
    assert "Panizza" not in str(res)
    assert "Glass" not in str(res)
    assert "Matteo Toffol" not in str(res)


def test_family_3_plus_counts_real_party_size():
    rows = [
        {
            "Nome e Cognome": "Paolo Test",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "3 o piu (Famiglia / Bambini)",
            "Nomi degli eventuali accompagnatori (+1 e/o figli)": "Diana T.\nSofia T. 10\nPatricia T. 8",
            "Servono posti letto? Se si', quanti?": "4",
            "Da dove vieni/viaggi?": "Oberbuchsiten, CH",
        }
    ]
    data = crunch_data(rows)
    guests = build_guests_data(rows)
    assert data["confirmed"] == 4
    assert guests["confirmed"][0]["party_size"] == 4
    assert guests["confirmed"][0]["plus_ones"] == 3


def test_dietary_filters_declined_and_placeholders_but_keeps_mixed_notes():
    rows = [
        {
            "Nome e Cognome": "Antonella T.",
            "Ci sarai martedi 29 Dicembre 2026?": "Purtroppo non riesco a venire 😢",
            "Quante persone sarete in totale (tu + accompagnatori)?": "0",
            "Intolleranze alimentari, allergie o diete particolari": "Celiaca!",
        },
        {
            "Nome e Cognome": "Marco B.",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "2 (Io + 1)",
            "Intolleranze alimentari, allergie o diete particolari": "Sara non mangia carne ( ma selvaggina e pesce si) io nessuna",
        },
        {
            "Nome e Cognome": "Vicky A.",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Intolleranze alimentari, allergie o diete particolari": "-",
        },
        {
            "Nome e Cognome": "Erin L.",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Intolleranze alimentari, allergie o diete particolari": "none",
        },
    ]
    data = crunch_data(rows)
    assert data["rompicoglioni"] == 1
    assert data["dietary_breakdown"]["celiaci"] == 0
    assert data["dietary_breakdown"]["altro"] == 1


def test_il_dave_form_row_deduplicates_verbal():
    rows = [
        {
            "Nome e Cognome": "IL DAVE",
            "Ci sarai martedi 29 Dicembre 2026?": "Si, ci saro assolutamente! 🎉",
            "Quante persone sarete in totale (tu + accompagnatori)?": "1 (Solo io)",
            "Da dove vieni/viaggi?": "Argenta",
        }
    ]
    res = build_guests_data(rows)
    assert len(res["confirmed"]) == 1
    assert res["confirmed"][0]["nickname"] == "IL Dave"
    assert not any(v["nickname"] == "IL Dave" for v in res["maybe_verbal"])




