# Compleanno Palladiano 2026 — Cron & Live Pulse Guide

Cross-machine guide (**Linux `pupurabbux`** & **macOS**) for running the recurring birthday monitoring loops and handing them over cleanly between agents.

## Repo-Local Skills
- **Visualization / 3-Line Pulse:** [`.agents/skills/compleanno-status-pulse/SKILL.md`](../../.agents/skills/compleanno-status-pulse/SKILL.md)
- **Cron Orchestration:** [`.agents/skills/compleanno-cron/SKILL.md`](../../.agents/skills/compleanno-cron/SKILL.md)

---

## 1. Live 15-Minute Colorful Pulse (`*/15 * * * *`)

Runs [`.agents/skills/compleanno-status-pulse/scripts/pulse.py`](../../.agents/skills/compleanno-status-pulse/scripts/pulse.py) and outputs **strictly 3 bulleted lines**:

```markdown
- 🍽️ **Ristorante:** 🟢 **58** a cena (+ 🟡 **9** in forse) · 👋 **2** solo saluto
- 🛏️ **Dormire (29→30):** 🟢 **28** letti (+ 🟡 **1** forse) — *(🏠 **20** Ai Dossi · 🏡 **8** altri)*
- 🚗 **Macchine & Giorni:** 🚙 **54** pers. in **32** auto · 🇮🇹 **28 dic (FE):** **7** · 🏛️ **30 dic (RA):** **10**
```

- **Zero clutter:** unchanged metrics show no extra text.
- **Delta highlighting:** changed numbers appear inline in italic with `🔴` (increase) or `🔻` (decrease) compared against `private/pulse_state.json`.
- **WhatsApp incoming peek:** reads `~/.wacli/wacli.db?mode=ro` (strictly read-only; safe even while `wacli` holds its store lock).

### Start on Any Machine (Agent `schedule` Tool)
Schedule with `CronExpression: "*/15 * * * *"` and prompt:
```text
Esegui `python3 .agents/skills/compleanno-status-pulse/scripts/pulse.py` seguendo `.agents/skills/compleanno-status-pulse/SKILL.md`.
Rispondi con il sunto colorato in MASSIMO 3 RIGHE puntate: ometti qualsiasi nota extra sui numeri invariati; evidenzia in corsivo con 🔴/🔻 solo i delta reali e eventuali messaggi WA rilevanti appena arrivati.
```

### One-Off Manual Test (Linux or macOS)
```bash
python3 .agents/skills/compleanno-status-pulse/scripts/pulse.py
```

### Switching Between `pupurabbux` and Mac
1. On the **old** machine, stop the active schedule (`manage_task` → `kill`) so you don't get double pings.
2. On the **new** machine, run `git pull`, verify `gws` auth (`GOOGLE_WORKSPACE_CLI_CONFIG_DIR=~/.config/gws-palladiusbonton gws auth status`), and start the `*/15 * * * *` schedule.
3. Optional: copy `private/pulse_state.json` if you want exact delta continuity across hosts (otherwise the first run initializes a fresh baseline).

---

## 2. Six-Hour RSVP & FOMO Sync (`0 */6 * * *`)

Keeps the public website data (`src/data/fomo.json`, `src/data/guests.json`) synced with the immutable Google Form + append-only `src/data/rsvp_deltas.csv`:

```bash
uv run scripts/sync_fomo.py
```

- Already runs automatically on GitHub Actions; locally you can also trigger it on demand after appending a row to `src/data/rsvp_deltas.csv`.
- **Never** edit the Google Form responses sheet manually for post-RSVP changes; always append a dated row to `src/data/rsvp_deltas.csv`.
