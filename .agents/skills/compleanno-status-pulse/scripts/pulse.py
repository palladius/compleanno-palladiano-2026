#!/usr/bin/env python3
"""Read-only 3-line colorful status pulse with stateful delta tracking."""

import datetime
import json
import os
import re
import shutil
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
STATE_FILE = ROOT / "private" / "pulse_state.json"
ENV_FILE = ROOT / ".env"


def load_env_var(name: str, default: str = "") -> str:
    if name in os.environ and os.environ[name]:
        return os.environ[name]
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == name:
                return v.strip().strip('"').strip("'")
    return default


def fetch_from_sheet(sheet_id: str) -> dict | None:
    gws_bin = (
        shutil.which("gws")
        or next((p for p in ("/opt/homebrew/bin/gws", "/home/linuxbrew/.linuxbrew/bin/gws", "/usr/local/bin/gws") if Path(p).exists()), "")
    )
    if not sheet_id or not gws_bin:
        return None
    env = os.environ.copy()
    env.setdefault("GOOGLE_WORKSPACE_CLI_CONFIG_DIR", str(Path.home() / ".config" / "gws-palladiusbonton"))
    try:
        out = subprocess.check_output(
            [
                gws_bin, "sheets", "spreadsheets", "values", "get",
                "--params", json.dumps({"spreadsheetId": sheet_id, "range": "LOGISTICA_LIVE!A1:P100"}),
            ],
            env=env,
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=15,
        )
        vals = json.loads(out).get("values", [])
    except Exception:
        return None

    yes_ppl = maybe_ppl = cars_ppl = cars_cnt = dossi = other = letti_forse = 0
    for r in vals[2:]:
        r = r + [""] * (16 - len(r))
        st = r[3].lower()
        ppl = int(r[4]) if r[4].strip().isdigit() else 0
        mezzo = r[9].lower()
        d29 = r[13].lower()
        cam = r[14].lower()
        if "sì" in st or st.strip() == "si":
            yes_ppl += ppl
            if "auto" in mezzo:
                cars_ppl += ppl
                cars_cnt += 1
            if d29.startswith("sì") or d29.startswith("si"):
                m = re.search(r"\d+", d29)
                b = int(m.group(0)) if m else ppl
                if "dossi" in cam:
                    dossi += b
                else:
                    other += b
        elif "forse" in st:
            maybe_ppl += ppl
            if "forse" in d29 or d29.startswith("sì"):
                m = re.search(r"\d+", d29)
                letti_forse += int(m.group(0)) if m else 1

    return {
        "cena_si": yes_ppl,
        "cena_forse": maybe_ppl,
        "letti_si": dossi + other,
        "letti_forse": letti_forse,
        "letti_dossi": dossi,
        "letti_altri": other,
        "auto_pers": cars_ppl,
        "auto_num": cars_cnt,
    }


def fetch_fallback_local() -> dict:
    fomo = json.loads((ROOT / "src" / "data" / "fomo.json").read_text(encoding="utf-8"))
    beds = json.loads((ROOT / "src" / "data" / "beds.json").read_text(encoding="utf-8"))
    structs = beds.get("summary", {}).get("structures", [])
    dossi = next((s.get("confirmed", 0) for s in structs if "Dossi" in s.get("name", "")), 0)
    other = sum(s.get("confirmed", 0) for s in structs if "Dossi" not in s.get("name", ""))
    return {
        "cena_si": fomo.get("confirmed", 0),
        "cena_forse": fomo.get("maybe", 0),
        "letti_si": dossi + other,
        "letti_forse": beds.get("summary", {}).get("maybe_beds", 0),
        "letti_dossi": dossi,
        "letti_altri": other,
        "auto_pers": 0,
        "auto_num": 0,
    }


def sync_wacli_once() -> None:
    wacli_bin = (
        shutil.which("wacli")
        or next((p for p in (str(Path.home() / ".local/bin/wacli"), "/opt/homebrew/bin/wacli", "/usr/local/bin/wacli") if Path(p).exists()), "")
    )
    if not wacli_bin:
        return
    try:
        subprocess.run(
            [wacli_bin, "sync", "--once", "--idle-exit", "3s"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=15,
            check=False,
        )
    except Exception:
        pass


def check_new_wa(last_ts: int) -> tuple[int, list[str]]:
    sync_wacli_once()
    db_path = Path.home() / ".wacli" / "wacli.db"
    if not db_path.exists():
        return last_ts, []
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        rows = conn.execute(
            """
            SELECT m.ts, COALESCE(c.name, m.chat_name, m.chat_jid), m.from_me, m.sender_name,
                   COALESCE(NULLIF(m.display_text, ''), NULLIF(m.text, ''), NULLIF(m.media_caption, ''), '')
            FROM messages m LEFT JOIN chats c ON m.chat_jid = c.jid
            WHERE m.ts > ? AND m.revoked = 0 AND (m.reaction_emoji IS NULL OR m.reaction_emoji = '')
            ORDER BY m.ts ASC
            """,
            (last_ts,),
        ).fetchall()
        conn.close()
    except Exception:
        return last_ts, []

    max_ts = last_ts
    notes = []
    for ts, cname, fm, sname, body in rows:
        if ts > max_ts:
            max_ts = ts
        if not fm and body:
            tstr = datetime.datetime.fromtimestamp(ts).strftime("%H:%M")
            notes.append(f"[{tstr}] {sname or cname}: {body.replace(chr(10), ' ')[:120]}")
    return max_ts, notes


def fmt_delta(val: int, label: str) -> str:
    if val == 0:
        return ""
    sign = "+" if val > 0 else ""
    icon = "🔴" if val > 0 else "🔻"
    return f"{icon} {sign}{val} {label}"


def main() -> None:
    prev = {}
    if STATE_FILE.exists():
        prev = json.loads(STATE_FILE.read_text(encoding="utf-8"))

    sheet_id = load_env_var("TRIX_MAGICO_ID") or load_env_var("PRIVATE_MASTER_SHEET_ID") or "1bJ5Ae1zAyR9NfkM9BUQIo6JBO8Pp0uxKGX0tiZlangM"
    live = fetch_from_sheet(sheet_id) or fetch_fallback_local()
    curr = {
        "cena_si": live["cena_si"],
        "cena_forse": live["cena_forse"],
        "solo_saluto": prev.get("solo_saluto", 2),
        "letti_si": live["letti_si"],
        "letti_forse": live["letti_forse"],
        "letti_dossi": live["letti_dossi"],
        "letti_altri": live["letti_altri"],
        "auto_pers": live["auto_pers"],
        "auto_num": live["auto_num"],
        "d28": prev.get("d28", 7),
        "d30": prev.get("d30", 10),
    }

    def diff_tags(pairs: list[tuple[str, str]]) -> str:
        if not prev:
            return ""
        tags = []
        for key, lbl in pairs:
            d = curr[key] - prev.get(key, curr[key])
            if d != 0:
                tags.append(fmt_delta(d, lbl))
        return f" *({', '.join(tags)})*" if tags else ""

    d_risto = diff_tags([("cena_si", "a cena"), ("cena_forse", "in forse"), ("solo_saluto", "solo saluto")])
    d_letti = diff_tags([("letti_si", "a dormire"), ("letti_dossi", "Ai Dossi"), ("letti_altri", "altri"), ("letti_forse", "letti forse")])
    d_log = diff_tags([("auto_num", "auto"), ("d28", "il 28 dic"), ("d30", "il 30 dic")])

    print(f"- 🍽️ **Ristorante:** 🟢 **{curr['cena_si']}** a cena (+ 🟡 **{curr['cena_forse']}** in forse) · 👋 **{curr['solo_saluto']}** solo saluto{d_risto}")
    print(f"- 🛏️ **Dormire (29→30):** 🟢 **{curr['letti_si']}** letti (+ 🟡 **{curr['letti_forse']}** forse) — *(🏠 **{curr['letti_dossi']}** Ai Dossi · 🏡 **{curr['letti_altri']}** altri)*{d_letti}")
    print(f"- 🚗 **Macchine & Giorni:** 🚙 **{curr['auto_pers']}** pers. in **{curr['auto_num']}** auto · 🇮🇹 **28 dic (FE):** **{curr['d28']}** · 🏛️ **30 dic (RA):** **{curr['d30']}**{d_log}")

    max_ts, wa_notes = check_new_wa(int(prev.get("last_wa_ts", 0)))
    if wa_notes:
        print("\n<!-- NEW_WA_INCOMING -->")
        for n in wa_notes:
            print(f"  {n}")

    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    new_state = dict(
        curr,
        updated_at=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        last_wa_ts=max_ts,
    )
    STATE_FILE.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
