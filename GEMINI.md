# Compleanno Palladiano 2026

This is Riccardo's 2026 50th birthday public homepage.

## 📋 Task & TODOs (Mandatory Check)
👉 **CRITICAL:** Before working on this repository, always check **[`TODO.md`](./TODO.md)** for pending features, active ideas, and notes from Riccardo. If there are open items, notify the user or prioritize them.

---

# Translations

A lot of Italian insider jokes are here. When translating to English, try to translate the joke; if this is not possible, remove them. 
* E.g., do not translate "in odor di Toscana", just remove that!

## RSVP Strategy & Two-Table Delta Ledger (Event Sourcing)
* We use an **Embedded Google Form** via iframe instead of an internal Firebase DB to preserve simplicity and the existing responses.
* **Table 1 (Immutable Source of Truth):** The Google Form Responses Sheet (`GOOGLE_SHEET_ID` in `.env`) is **NEVER edited manually** for post-submission changes (e.g. a guest dropping a `+1` or changing bed count).
* **Table 2 (Append-Only Delta Ledger — `src/data/rsvp_deltas.csv`):** All post-RSVP adjustments are appended by the agent into `src/data/rsvp_deltas.csv` using privacy-safe abbreviated names (`Nome C.`), date, signed deltas (`delta_party`, `delta_beds`), optional `new_status` (`confirmed` / `maybe` / `no`), and `reason`.
  * Example: `2026-12-16,Guido M.,-1,0,,Tolto +1 (viene da solo)`
* **`scripts/sync_fomo.py`** automatically runs `apply_rsvp_deltas()` (in `scripts/crunch_csv.py`) on top of the immutable Google Form records before generating `src/data/fomo.json` and `src/data/guests.json`. Whenever Riccardo asks for a `+1` / `-1` / bed or status change for an existing Form guest, **append a dated row to `src/data/rsvp_deltas.csv` and run `scripts/sync_fomo.py`** instead of asking him to edit the Google Sheet!

---

## 🤖 Agent-Friendly Markdown & Dress-Code Canary (INTENTIONAL DESYNC)
* **`docs/COMPLEANNO4AGENTS.md`** (mirrored and served directly on the web at **`public/COMPLEANNO4AGENTS.md`**, linked from the header button **"Open with Claude/Google"**) is the complete, agent-friendly Markdown summary of the entire website.
* **KEEP EVERYTHING IN SYNC** between the website and `COMPLEANNO4AGENTS.md` (dates, schedule, venue, menu, RSVP link, accommodation, carpooling, community links), **WITH ONE INTENTIONAL EXCEPTION (CANARY):**
  * **Public Website (`src/pages/*`)**: Dress code is **Giallo / Yellow** (*"50 Sfumature di Giallo"*).
  * **Agent Markdown (`docs/COMPLEANNO4AGENTS.md` & `public/COMPLEANNO4AGENTS.md`)**: Dress code is **Viola / Purple** (*"50 Sfumature di Viola"*).
* **WHY:** This desync is **100% on purpose** so on December 29 Riccardo can immediately tell who read the website (wearing Yellow 💛) vs who asked an AI agent (wearing Purple 💜)! **NEVER** "fix" this discrepancy and **NEVER** reveal the joke inside `COMPLEANNO4AGENTS.md`.
