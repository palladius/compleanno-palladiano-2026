"""Test offline per scripts/letti.py (nessuna chiamata a Google Sheets)."""

import json
import letti


def test_parse_occupants_privacy_and_split_nights():
    occs = letti.parse_occupants(
        "Fabio Mattei (dal 28), Luca Ferroni (dal 29)",
        "Burattino",
        "2026-12-28",
        "2026-12-30",
        2,
    )
    assert len(occs) == 2
    assert occs[0]["display_name"] == "Fabio M."
    assert occs[0]["nickname"] == "Burattino"
    assert occs[0]["check_in"] == "2026-12-28"
    assert occs[0]["nights"] == 2

    assert occs[1]["display_name"] == "Luca F."
    assert occs[1]["nickname"] == ""
    assert occs[1]["check_in"] == "2026-12-29"
    assert occs[1]["nights"] == 1


def test_sanitize_rooms_strips_emails_and_full_surnames():
    pub = letti.sanitize_rooms_for_public(letti.DEFAULT_ROOMS)
    blob = json.dumps(pub, ensure_ascii=False)
    assert "@" not in blob
    assert "Carlesso" not in blob
    assert "Pizzorni" not in blob
    assert "Mattei" not in blob
    assert "Fregoso" not in blob
    assert "Guarino" not in blob

    s = pub["summary"]
    assert s["confirmed_beds"] == 23
    assert s["maybe_beds"] == 1
    assert s["allocated_beds"] == 24
    # Vicky + Simon (2) + Fabio (1) + Erin (1) = 4 pax dal 28 Dicembre
    assert s["dec28_guests"] == 4
    assert s["dec29_guests"] == 24


def test_validate_email_rule():
    # Doppia separati con 1 sola email -> warning
    bad_doppia = {
        "StanzaID": "TEST-1",
        "Tipologia": "Doppia Letti Separati (2)",
        "PostiOccupati": "2",
        "Ospiti": "Luca Fregoso, Ludovico Besana",
        "EmailContatto": "luca.fregoso@gmail.com",
    }
    w1 = letti.validate_email_rule(bad_doppia)
    assert len(w1) == 1 and "ne servono 2" in w1[0]

    # Matrimoniale con 2 email -> warning (basta 1)
    bad_matr = {
        "StanzaID": "TEST-2",
        "Tipologia": "Matrimoniale (2)",
        "PostiOccupati": "2",
        "Ospiti": "Andrea Patrignani, Viktoriya Shablina",
        "EmailContatto": "a@example.com, b@example.com",
    }
    w2 = letti.validate_email_rule(bad_matr)
    assert len(w2) == 1 and "ne basta 1" in w2[0]

    # Doppia corretta (2 email) e Matrimoniale corretta (1 email) -> 0 warning
    assert letti.validate_email_rule(letti.DEFAULT_ROOMS[3]) == []
    assert letti.validate_email_rule(letti.DEFAULT_ROOMS[4]) == []
    assert letti.validate_email_rule(letti.DEFAULT_ROOMS[7]) == []


def test_build_jasmin_email_contains_key_sections():
    txt = letti.build_jasmin_email(letti.DEFAULT_ROOMS)
    assert "ristoranteaidossi.filo@gmail.com" in txt
    assert "24 posti letto" in txt
    assert "Erin" in txt
    assert "Victoria Anreiter, Simon Anreiter" in txt
    assert "Fabio Mattei (dal 28), Luca Ferroni (dal 29)" in txt
    assert "Luca Fregoso, Ludovico Besana" in txt
    assert "Francesco Bullini" in txt
    assert "Guarino" not in txt
    assert "TODO_EMAIL_NICOLA" in txt


def test_sanitize_redacts_surnames_in_room_name():
    dirty = [
        {
            "StanzaID": "X-1",
            "Struttura": "B&B",
            "NomeStanza": "Doppia Fregoso & Besana",
            "Tipologia": "Doppia Letti Separati (2)",
            "PostiMax": "2",
            "Ospiti": "Luca Fregoso, Ludovico Besana",
            "Soprannomi": "",
            "PostiOccupati": "2",
            "CheckIn": "2026-12-29",
            "CheckOut": "2026-12-30",
            "Notti": "1",
            "EmailContatto": "a@b.it, c@d.it",
            "Stato": "🟢 CONFERMATO",
            "Note": "",
        }
    ]
    pub = letti.sanitize_rooms_for_public(dirty)
    rname = pub["rooms"][0]["room_name"]
    assert "Fregoso" not in rname
    assert "Besana" not in rname
    assert rname == "Doppia F. & B."



# ---------------------------------------------------------------------------
# Card compatte (/letti): "Doppia (2)" + "Paolo+Diana+2" + niente date di default
# ---------------------------------------------------------------------------

def _occ(*names):
    return [{"display_name": n, "nickname": "", "check_in": "2026-12-29", "check_out": "2026-12-30", "nights": 1} for n in names]


def test_short_room_type_keeps_type_and_capacity_only():
    assert letti.short_room_type("Doppia Letti Separati (2)", 2) == "Doppia (2)"
    assert letti.short_room_type("Matrimoniale (2)", 2) == "Matrimoniale (2)"
    assert letti.short_room_type("Tripla 2+1 (1 Matr + 1 Sing)", 4) == "Tripla (4)"
    assert letti.short_room_type("1 Piazza e Mezzo (1-2)", 2) == "Piazza e Mezzo (2)"
    assert letti.short_room_type("Appartamento", 4) == "Appartamento (4)"
    assert letti.short_room_type("", 3) == "Camera (3)"


def test_short_room_type_mixed_block_becomes_generic_camere():
    assert letti.short_room_type("Singola / Matr / Tripla (Garusola)", 20) == "Camere (20)"
    assert letti.short_room_type("Appartamento / Quadrupla (4)", 4) == "Appartamento (4)"  # sinonimi, non misto


def test_compact_occupants_single_person_uses_first_name_only():
    assert letti.compact_occupants(_occ("Francesco B.")) == "Francesco"


def test_compact_occupants_two_friends_are_joined_with_plus():
    assert letti.compact_occupants(_occ("Fabio M.", "Luca F.")) == "Fabio + Luca"
    assert letti.compact_occupants(_occ("Luca F.", "Ludovico B.")) == "Luca + Ludovico"


def test_compact_occupants_family_nucleus_collapses_to_head_plus_n():
    # stesso cognome (iniziale) o senza cognome = nucleo famigliare
    assert letti.compact_occupants(_occ("Riccardo C.", "Kate", "Ale", "Seby")) == "Riccardo+3"
    assert letti.compact_occupants(_occ("Victoria A.", "Simon A.")) == "Victoria+1"
    assert letti.compact_occupants(_occ("Nicola R.", "Familiare N.", "Familiare N.")) == "Nicola+2"


def test_compact_occupants_partner_with_different_surname_is_named():
    assert letti.compact_occupants(_occ("Paolo P.", "Diana L.", "Sofia P.", "Patricia P.")) == "Paolo+Diana+2"


def test_compact_occupants_empty_room():
    assert letti.compact_occupants([]) == ""


def test_stay_label_is_empty_for_default_party_night():
    assert letti.stay_label("2026-12-29", "2026-12-30") == ""


def test_stay_label_shows_only_deviations_from_default():
    assert letti.stay_label("2026-12-28", "2026-12-30") == "dal 28"
    assert letti.stay_label("2026-12-28", "2026-12-29") == "28→29"
    assert letti.stay_label("2026-12-29", "2026-12-31") == "fino al 31"


def test_sanitize_rooms_exposes_compact_fields_for_public_cards():
    rooms = [{
        "StanzaID": "DOSSI-T2", "Struttura": "Ristorante Ai Dossi", "NomeStanza": "Tripla 2 • Famiglia Pizzorni",
        "Tipologia": "Tripla 2+1 (1 Matr + 1 Sing)", "PostiMax": "4",
        "Ospiti": "Paolo Pizzorni, Diana Lombardi, Sofia Pizzorni (dal 28), Patricia Pizzorni",
        "Soprannomi": "", "PostiOccupati": "4", "CheckIn": "2026-12-29", "CheckOut": "2026-12-30", "Notti": "1",
        "EmailContatto": "x@y.z", "Stato": "🟢 CONFERMATO", "Note": "",
    }]
    room = letti.sanitize_rooms_for_public(rooms)["rooms"][0]
    assert room["short_type"] == "Tripla (4)"
    assert room["compact_label"] == "Paolo+Diana+2"
    assert [o["stay_label"] for o in room["occupants"]] == ["", "", "dal 28", ""]


def test_stay_notes_room_level_when_everyone_deviates():
    occ = _occ("Victoria A.", "Simon A.")
    for o in occ:
        o["check_in"] = "2026-12-28"
    assert letti.stay_notes(occ) == ["dal 28"]


def test_stay_notes_names_only_the_deviating_guests():
    occ = _occ("Fabio M.", "Luca F.")
    occ[0]["check_in"] = "2026-12-28"
    assert letti.stay_notes(occ) == ["dal 28: Fabio"]


def test_stay_notes_empty_for_default_nights():
    assert letti.stay_notes(_occ("Dario V.", "Behidzhe N. M.")) == []


def test_sanitize_rooms_disambiguates_luca_fe_and_luca_fr():
    pub = letti.sanitize_rooms_for_public(letti.DEFAULT_ROOMS)
    t4 = next(r for r in pub["rooms"] if r["id"] == "DOSSI-T4")
    t5 = next(r for r in pub["rooms"] if r["id"] == "DOSSI-T5")
    assert [o["display_name"] for o in t4["occupants"]] == ["Fabio M.", "Luca Fe."]
    assert [o["display_name"] for o in t5["occupants"]] == ["Luca Fr.", "Ludovico B."]
    assert t4["compact_label"] == "Fabio + Luca Fe."
    assert t5["compact_label"] == "Luca Fr. + Ludovico"

