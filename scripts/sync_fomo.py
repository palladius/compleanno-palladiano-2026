# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "gspread",
#     "python-dotenv"
# ]
# ///

import os
import json
import gspread
from dotenv import load_dotenv

from crunch_csv import apply_rsvp_deltas, crunch_data, build_guests_data, reconcile_cars, parse_hashtags

load_dotenv()

SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
TRIX_MAGICO_ID = os.getenv("TRIX_MAGICO_ID", "1bJ5Ae1zAyR9NfkM9BUQIo6JBO8Pp0uxKGX0tiZlangM")
CREDENTIALS_FILE = "private/fomo-reader.json"
OUTPUT_FILE = "src/data/fomo.json"
GUESTS_OUTPUT_FILE = "src/data/guests.json"

if not SHEET_ID:
    print("Error: GOOGLE_SHEET_ID not found in .env")
    exit(1)

if not os.path.exists(CREDENTIALS_FILE):
    print(f"Error: {CREDENTIALS_FILE} not found. Please run scripts/setup_service_account.sh first.")
    exit(1)

print("Authenticating with Google Sheets...")
gc = gspread.service_account(filename=CREDENTIALS_FILE)

print("Fetching spreadsheet...")
sh = gc.open_by_key(SHEET_ID)
worksheet = sh.get_worksheet(0) # Get first sheet

records = worksheet.get_all_records()
print(f"Fetched {len(records)} records from Google Sheets.")

# Read old data to compare
old_records = 0
if os.path.exists(OUTPUT_FILE):
    try:
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            old_data = json.load(f)
            old_records = old_data.get("total_records", 0)
    except Exception:
        pass

# Apply append-only RSVP delta ledger (src/data/rsvp_deltas.csv) on top of immutable Form rows
records = apply_rsvp_deltas(records)

# Crunch the data using the unified logic
data = crunch_data(records)
guests_data = build_guests_data(records)

# Sync Soprannome & comma-separated Hashtags from MASTER_INVITATI on Trix Magico (if available)
try:
    sh_magico = gc.open_by_key(TRIX_MAGICO_ID)
    ws_master = sh_magico.worksheet("MASTER_INVITATI")
    m_rows = ws_master.get_all_records()
    master_by_idx = {}
    master_by_nick = {}
    for mr in m_rows:
        rid = str(mr.get("ID", "")).strip()
        nick = str(mr.get("Soprannome", "")).strip()
        tags = parse_hashtags(str(mr.get("Hashtags", "")))
        if rid.startswith("F-") and rid[2:].isdigit():
            master_by_idx[f"guest-{int(rid[2:])}"] = (nick, tags)
        if nick:
            master_by_nick[nick.lower()] = (nick, tags)
    for g in guests_data.get("confirmed", []) + guests_data.get("maybe_form", []) + guests_data.get("maybe_verbal", []):
        gid = g.get("id", "")
        gnick = (g.get("nickname") or "").lower()
        override = master_by_idx.get(gid) or (master_by_nick.get(gnick) if gnick else None)
        if override:
            o_nick, o_tags = override
            if o_nick and not g.get("nickname"):
                g["nickname"] = o_nick
            if o_tags:
                merged_tags = list(dict.fromkeys((g.get("hashtags") or []) + o_tags))
                g["hashtags"] = merged_tags
    print("Synced Soprannome & Hashtags from Trix Magico (MASTER_INVITATI).")
except Exception as e:
    print(f"Note: could not sync MASTER_INVITATI hashtags ({e})")

new_records = data.get("total_records", 0)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

with open(GUESTS_OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(guests_data, f, indent=2, ensure_ascii=False)

if new_records > old_records:
    print(f"\033[92m🎉 Nuovi records! {old_records} -> {new_records}\033[0m")
elif new_records < old_records:
    print(f"\033[91m⚠️ Record diminuiti? {old_records} -> {new_records}\033[0m")
else:
    print(f"\033[90mNessun nuovo record (sempre {new_records}). Aumenta la fomo!\033[0m")

if data.get("cities"):
    print("\n🏙️  Città con più di 1 invitato:")
    for city, count in data["cities"].items():
        print(f"  - {city}: {count}")

warnings = reconcile_cars(guests_data)
if warnings:
    print("\n🚗 Riconciliazione Mappa Auto (src/data/cars.json):")
    for w in warnings:
        print(f"  - {w}")

print(f"\nSuccessfully synced from Trix and updated {OUTPUT_FILE}!")
