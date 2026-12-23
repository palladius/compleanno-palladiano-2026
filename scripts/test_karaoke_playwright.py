#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///

"""
Live Playwright E2E test for /karaoke/ and persistent ViewTransitions audio continuity.
Verifies:
  1. Direct (hard) load of /compleanno-palladiano-2026/karaoke/ binds Play/Pause, lyric clicks,
     section jump pills, scrubbing progress bar, ArrowLeft/ArrowRight (+/-5s), Space, Party Mode.
  2. Soft ViewTransitions navigation: Home -> /karaoke/ -> /programma/ keeps the exact same
     <audio id="palladianoGlobalAudio"> playing continuously without resetting to 0.
"""

import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parent.parent
PORT = 4399
BASE = f"http://127.0.0.1:{PORT}/compleanno-palladiano-2026"


def main() -> None:
    proc = subprocess.Popen(
        ["npx", "astro", "preview", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=REPO,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        # Wait for preview server
        import urllib.request
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"{BASE}/karaoke/", timeout=2) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(0.25)
        else:
            raise RuntimeError("Astro preview server failed to start")

        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(
                    channel="chrome",
                    headless=True,
                    args=["--autoplay-policy=no-user-gesture-required"],
                )
            except Exception:
                browser = p.chromium.launch(
                    headless=True,
                    args=["--autoplay-policy=no-user-gesture-required"],
                )
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            console_errors = []
            page.on("pageerror", lambda err: console_errors.append(str(err)))

            # =========================================================
            # TEST 1: DIRECT HARD LOAD OF /karaoke/
            # =========================================================
            print("🧪 Test 1: Direct hard load of /karaoke/ ...")
            page.goto(f"{BASE}/karaoke/", wait_until="networkidle")
            page.wait_for_timeout(400)

            assert page.locator("#palladianoGlobalAudio").count() == 1, "Global audio element missing"
            assert page.locator("#karaokeStage").get_attribute("data-karaoke-bound") == "1", "Karaoke script did NOT bind!"

            # Click Play button
            page.click("#kPlayBtn")
            page.wait_for_timeout(600)
            paused_after_play = page.evaluate("document.getElementById('palladianoGlobalAudio').paused")
            assert paused_after_play is False, "Audio stayed paused after clicking #kPlayBtn!"
            play_label = page.locator("#kPlayLabel").inner_text()
            assert "Pausa" in play_label, f"Expected '⏸ Pausa', got '{play_label}'"
            print(f"   ✅ #kPlayBtn works (label='{play_label}', playing=True)")

            # Click a specific lyric line ("Ho fatto jackpot, the unicorn!" at 65.25s)
            jackpot_line = page.locator('.k-line[data-time="65.25"]')
            jackpot_line.click()
            page.wait_for_timeout(450)
            t_after_click = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            assert 64.5 <= t_after_click <= 68.0, f"Lyric click did not seek! currentTime={t_after_click}"
            assert "is-active" in (jackpot_line.get_attribute("class") or ""), "Clicked lyric line did not become .is-active!"
            cur_time_text = page.locator("#kCurrentTime").inner_text()
            assert cur_time_text.startswith("1:0"), f"Expected 1:05..1:07, got {cur_time_text}"
            print(f"   ✅ Clicking lyric line jumped to {t_after_click:.2f}s ({cur_time_text}) & highlighted .is-active")

            # Click section jump pill (Bridge — Brindisi at 107.25s)
            page.locator('.k-sec-pill', has_text="Bridge").click()
            page.wait_for_timeout(350)
            t_bridge = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            assert 106.5 <= t_bridge <= 110.0, f"Section pill did not seek! currentTime={t_bridge}"
            print(f"   ✅ Section pill jump worked ({t_bridge:.2f}s)")

            # ArrowLeft / ArrowRight +/-5s
            page.keyboard.press("ArrowLeft")
            page.wait_for_timeout(200)
            t_rew = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            assert t_rew < t_bridge - 3.0, f"ArrowLeft did not rewind 5s! before={t_bridge}, after={t_rew}"
            page.keyboard.press("ArrowRight")
            page.wait_for_timeout(200)
            t_fwd = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            assert t_fwd > t_rew + 3.0, f"ArrowRight did not forward 5s! before={t_rew}, after={t_fwd}"
            print(f"   ✅ Keyboard ArrowLeft/ArrowRight ±5s worked ({t_rew:.1f}s -> {t_fwd:.1f}s)")

            # Click scrubbing progress bar (~25% of 145s = ~36s)
            pbar = page.locator("#kProgressBar")
            pbar.scroll_into_view_if_needed()
            box = pbar.bounding_box()
            assert box is not None
            page.mouse.click(box["x"] + box["width"] * 0.25, box["y"] + box["height"] / 2)
            page.wait_for_timeout(300)
            t_scrub = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            assert 28.0 <= t_scrub <= 44.0, f"Progress bar scrub failed! currentTime={t_scrub}"
            print(f"   ✅ Scrubbing progress bar click worked ({t_scrub:.1f}s)")

            # Spacebar toggles pause
            page.keyboard.press("Space")
            page.wait_for_timeout(250)
            assert page.evaluate("document.getElementById('palladianoGlobalAudio').paused") is True, "Space did not pause"
            page.keyboard.press("Space")
            page.wait_for_timeout(250)
            assert page.evaluate("document.getElementById('palladianoGlobalAudio').paused") is False, "Space did not resume"
            print("   ✅ Spacebar Play/Pause toggle worked")

            # Party mode toggle
            page.click("#btnPartyMode")
            assert "party-mode" in (page.locator("#karaokePage").get_attribute("class") or "")
            print("   ✅ Party/TV mode toggle worked")

            # =========================================================
            # TEST 2: CONTINUOUS AUDIO ACROSS VIEWTRANSITIONS NAVIGATION
            # =========================================================
            print("🧪 Test 2: Continuous playback across /karaoke/ -> /programma/ -> /karaoke/ ...")
            t_before_nav = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            page.locator('header a[href$="/programma"]').first.click()
            page.wait_for_url("**/programma**", timeout=5000)
            page.wait_for_timeout(700)
            t_on_programma = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            paused_on_programma = page.evaluate("document.getElementById('palladianoGlobalAudio').paused")
            assert paused_on_programma is False, "Audio stopped on navigation to /programma!"
            assert t_on_programma >= t_before_nav, f"Audio RESET on navigation! before={t_before_nav:.2f}, after={t_on_programma:.2f}"
            assert page.locator("#bgAudioPill").is_visible(), "Floating mini-player should be visible on /programma!"
            print(f"   ✅ Audio persisted seamlessly across /karaoke/ -> /programma/ ({t_before_nav:.2f}s -> {t_on_programma:.2f}s)!")

            # Click floating mini-player's Karaoke button to return to /karaoke/
            page.click(".bg-audio-karaoke-btn")
            page.wait_for_url("**/karaoke**", timeout=5000)
            page.wait_for_timeout(500)
            t_back_karaoke = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            assert t_back_karaoke >= t_on_programma, f"Audio RESET returning to /karaoke/! before={t_on_programma:.2f}, after={t_back_karaoke:.2f}"
            assert page.locator("#karaokeStage").get_attribute("data-karaoke-bound") == "1", "Karaoke did not re-bind after soft navigation!"
            # Verify clicking a lyric line still works after soft navigation!
            page.locator('.k-line[data-time="38.95"]').click()
            page.wait_for_timeout(300)
            t_chorus = page.evaluate("document.getElementById('palladianoGlobalAudio').currentTime")
            assert 38.0 <= t_chorus <= 41.5, f"Lyric click failed after soft nav! currentTime={t_chorus}"
            print(f"   ✅ Soft nav back to /karaoke/ preserved audio ({t_on_programma:.2f}s -> {t_back_karaoke:.2f}s) & bound all controls (chorus jump={t_chorus:.2f}s)!")

            assert not console_errors, f"Uncaught page errors: {console_errors}"
            browser.close()
            print("\n🎉 ALL PLAYWRIGHT E2E KARAOKE & CONTINUITY TESTS PASSED!")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
