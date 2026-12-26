---
name: compleanno-status-pulse
description: 3-line colorful emoji status pulse for Compleanno Palladiano 2026 with stateful delta tracking (private/pulse_state.json) — highlights only real changes (+1/-1) in italic with red markers.
---

# Compleanno Status Pulse (`compleanno-status-pulse`)

## Purpose
Produce a **strictly 3-line bulleted**, colorful, emoji-rich status summary of Riccardo's 50th birthday (**29 Dec 2026**) with **stateful diffing** against `private/pulse_state.json`.

## How to Run
Run the bundled read-only script from the repository root:
```bash
python3 .agents/skills/compleanno-status-pulse/scripts/pulse.py
```
- Reads `TRIX_MAGICO_ID` from `.env` (tab `LOGISTICA_LIVE`) via `gws` when available, or falls back to local `src/data/fomo.json` + `src/data/beds.json`.
- Optionally checks `~/.wacli/wacli.db` in **read-only mode** (`?mode=ro`) for new incoming messages since `last_wa_ts` (NEVER sends messages).
- Diffs current metrics against `private/pulse_state.json` (gitignored) and updates it.

## Output Format (STRICTLY 3 SEPARATE BULLET LINES)
Always use Markdown bullet points (`- `) so chat renderers never collapse the 3 lines into a single paragraph:

```markdown
- 🍽️ **Ristorante:** 🟢 **<cena_si>** a cena (+ 🟡 **<cena_forse>** in forse) · 👋 **<solo_saluto>** solo saluto *<delta_ristorante>*
- 🛏️ **Dormire (29→30):** 🟢 **<letti_si>** letti (+ 🟡 **<letti_forse>** forse) — *(🏠 **<letti_dossi>** Ai Dossi · 🏡 **<letti_altri>** altri)* *<delta_dormire>*
- 🚗 **Macchine & Giorni:** 🚙 **<auto_pers>** pers. in **<auto_num>** auto · 🇮🇹 **28 dic (FE):** **<d28>** · 🏛️ **30 dic (RA):** **<d30>** *<delta_logistica>*
```

## Delta Highlighting Rules
- **No change:** omit the delta completely — zero clutter, never write *"nessuna variazione"*.
- **Changed metric:** append the signed delta inline in **italic** with a red/direction marker (`🔴` / `🔺` / `🔻`):
  - Examples: `*(🔴 +2 a cena)*`, `*(🔴 +1 a dormire Ai Dossi)*`, `*(🔻 -1 in forse)*`, `*(🔴 +1 il 30 dic)*`.
- If a new WhatsApp message mentions a concrete guest update not yet reflected in `LOGISTICA_LIVE`, include a brief italic tag inline on the matching line.
