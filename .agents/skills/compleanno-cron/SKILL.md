---
name: compleanno-cron
description: Cross-machine (Linux pupurabbux & macOS) orchestration skill for Compleanno Palladiano 2026 recurring crons — 15-minute live status pulse (compleanno-status-pulse) and 6-hour RSVP sync.
---

# Compleanno Cron Orchestration (`compleanno-cron`)

## Purpose
Standardize how any agent on **Linux (`pupurabbux`)** or **macOS** sets up, runs, hands over, or pauses the recurring birthday monitoring crons without duplicating notifications or losing delta state.

## The Two Loops
1. **15-Minute Live Pulse (`*/15 * * * *`)** — Interactive agent schedule (`schedule` tool)
   - Invokes `.agents/skills/compleanno-status-pulse/scripts/pulse.py`.
   - Emits the **strictly 3-line bulleted** colorful emoji summary, highlighting only real deltas in italic (`🔴`/`🔻`) vs `private/pulse_state.json`.
   - Read-only across Google Sheets (`LOGISTICA_LIVE`) and local WhatsApp DB (`~/.wacli/wacli.db?mode=ro`).
2. **6-Hour RSVP & FOMO Sync (`0 */6 * * *`)** — Host cron / GitHub Actions
   - Runs `uv run scripts/sync_fomo.py` to pull immutable Form responses + apply `src/data/rsvp_deltas.csv` → regenerate `src/data/fomo.json` and `src/data/guests.json`.

## Cross-Machine Compatibility (Linux vs macOS)
| Dependency | Linux (`pupurabbux`) | macOS |
| :--- | :--- | :--- |
| **`gws` binary** | `/home/linuxbrew/.linuxbrew/bin/gws` | `/opt/homebrew/bin/gws` (or `which gws`) |
| **`gws` config dir** | `~/.config/gws-palladiusbonton` | `~/.config/gws-palladiusbonton` |
| **`wacli` DB (read-only)** | `~/.wacli/wacli.db` | `~/.wacli/wacli.db` |
| **State file (gitignored)** | `private/pulse_state.json` | `private/pulse_state.json` |

> **Anti-collision rule:** Only keep the **15-minute interactive `schedule` cron** active on **one machine at a time** (whichever machine Riccardo is actively using). Before switching machines, pause/kill the old session's schedule with `manage_task(Action="kill")` and start it on the new machine using the prompt template in [`docs/cron/README.md`](../../../docs/cron/README.md).

## Safety Rules
- **Strictly read-only** during cron runs: NEVER send WhatsApp messages or edit Google Sheets automatically from a cron trigger.
- **Public repo hygiene:** `private/pulse_state.json` and `private/logistica_live.csv` stay gitignored under `private/`.
- **OAuth token check:** If `gws` returns `invalid_grant`, `pulse.py` falls back gracefully to local `src/data/fomo.json` + `src/data/beds.json`; remind Riccardo to re-run `GOOGLE_WORKSPACE_CLI_CONFIG_DIR=~/.config/gws-palladiusbonton gws auth login`.
