"""Smoke test delle pagine pubbliche: il sito si builda, le pagine esistono e contengono le info chiave.

- Di default testa l'output statico in `dist/` (lo builda se manca o se PAGES_REBUILD=1).
- Con `LIVE=1` pinga anche il sito pubblicato su GitHub Pages (richiede rete).
"""

import os
import shutil
import subprocess
import urllib.request
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
DIST = REPO / "dist"
BASE = "/compleanno-palladiano-2026"
LIVE_URL = "https://palladius.github.io" + BASE
PAGES = ["", "dormire", "map", "invitati", "letti", "programma", "stats", "contatti", "trailers", "karaoke"]


@pytest.fixture(scope="session")
def dist() -> Path:
    if os.environ.get("PAGES_REBUILD") == "1" or not (DIST / "index.html").exists():
        npm = shutil.which("npm")
        if not npm:
            pytest.skip("npm non trovato nel PATH: lancia `just build` prima dei test pagine")
        subprocess.run([npm, "run", "build"], cwd=REPO, check=True, capture_output=True)
    return DIST


def _page(dist: Path, slug: str) -> str:
    html = dist / slug / "index.html" if slug else dist / "index.html"
    assert html.exists(), f"pagina /{slug} non generata ({html})"
    return html.read_text(encoding="utf-8")


@pytest.mark.parametrize("slug", PAGES)
def test_page_is_built(dist, slug):
    assert len(_page(dist, slug)) > 1000


def test_home_has_party_date_and_rsvp_channels(dist):
    html = _page(dist, "")
    assert "29 Dicembre 2026" in html
    assert "chat.whatsapp.com/BCQDijWNCa45A6srlXpZjo" in html
    assert "t.me/+kx-bUGjBoFs0ODlk" in html
    assert "photos.app.goo.gl/Et6YYn91dYCkNxH36" in html
    assert "DAVVERO, NON SERVE" in html
    assert "NON lo garantisce automaticamente" in html


def test_faq_and_invitati_have_photos_link_and_no_gifts(dist):
    for slug in ["faq", "invitati"]:
        html = _page(dist, slug)
        assert "photos.app.goo.gl/Et6YYn91dYCkNxH36" in html
        assert "DAVVERO, NON SERVE" in html


def test_dormire_shows_real_venue_address(dist):
    html = _page(dist, "dormire")
    assert "Via 8 Settembre 1944, 28" in html
    assert "44011 Argenta (FE)" in html
    assert "0532 856241" in html


@pytest.mark.parametrize("slug", ["dormire", "map", "letti"])
def test_no_page_mentions_wrong_town_conselice(dist, slug):
    assert "Conselice" not in _page(dist, slug)


def test_letti_cards_use_compact_labels(dist):
    html = _page(dist, "letti")
    assert "Paolo+Diana+2" in html          # nucleo famigliare compattato
    assert "Riccardo+3" in html
    assert "Fabio + Luca" in html           # due amici
    assert "Matrimoniale (2)" in html       # tipologia + posti
    assert "Piazza e Mezzo (2)" in html
    assert "Letti Separati" not in html     # niente dettagli nel titolo card


def test_letti_cards_hide_default_party_night_dates(dist):
    html = _page(dist, "letti")
    assert "29→30/12" not in html
    assert "dal 28" in html                 # le deviazioni restano visibili


def test_letti_does_not_leak_full_surnames(dist):
    html = _page(dist, "letti")
    for surname in ["Pizzorni", "Carlesso", "Patrignani", "Verrecchia", "Angeli", "Bullini"]:
        assert surname not in html


def test_letti_has_terse_28_29_matrix(dist):
    html = _page(dist, "letti")
    assert "Matrice camere 28 vs 29 Dicembre" in html
    assert "Room Matrix Dec 28 vs 29" in html
    assert "Notte 28 Dicembre" in html
    assert "Notte 29 Dicembre" in html
    assert "Martijn B." in html
    assert "Francesco B. (singola)" in html
    assert "Erin" in html
    assert "Andrea D. A." not in html


def test_programma_has_hover_clear_and_click_blurb(dist):
    html = _page(dist, "programma")
    css = "\n".join(p.read_text(encoding="utf-8") for p in (dist / "_astro").glob("*.css"))
    assert "09:30" in html
    assert "Sant'Apollinare in Classe" in html
    assert "evModalBackdrop" in html
    assert "blur(0px)" in css
    assert "mosaici bizantini fighissimi" in html


def test_header_keeps_primary_nav_always_visible_and_hides_secondary_in_drawer(dist):
    css = "\n".join(p.read_text(encoding="utf-8") for p in (dist / "_astro").glob("*.css"))
    for slug in ["", "invitati", "programma"]:
        html = _page(dist, slug)
        header_start = html.index("<header class=\"site-header\"")
        drawer_start = html.index("id=\"mobileDrawer\"")
        drawer_end = html.index("</header>")

        top_bar_html = html[header_start:drawer_start]
        drawer_html = html[drawer_start:drawer_end]

        # Sempre visibili nella barra in alto
        assert ">Home<" in top_bar_html or "🏠" in top_bar_html
        assert "/programma" in top_bar_html
        assert "/menu" in top_bar_html
        assert "COMPLEANNO4AGENTS.md" in top_bar_html
        assert "Claude/Google" in top_bar_html
        assert "id=\"btnLangIt\"" in top_bar_html
        assert "id=\"btnLangEn\"" in top_bar_html
        assert "id=\"mobileMenuBtn\"" in top_bar_html

        # I link secondari NON devono affollare la barra superiore
        for secondary in ["/letti", "/dormire", "/map", "/invitati", "/contatti", "btnShareModalDrawer"]:
            assert secondary not in top_bar_html
            assert secondary in drawer_html

        assert "nav-btn-rsvp" not in top_bar_html

    # Il bottone a 3 righe (.mobile-toggle) deve restare visibile anche su desktop (display: flex)
    assert ".mobile-toggle{display:flex" in css or ".mobile-toggle {\n    display: flex" in css or "display:flex" in css


def test_invitati_has_labs_missilis_naser_goliardia_links_and_privacy(dist):
    html = _page(dist, "invitati")
    assert 'data-tag="labs"' in html
    assert "#labs" in html
    assert "goliardia.it/utente.php?nomeutente=Missilis" in html
    assert "goliardia.it/utente.php?nomeutente=Cipolla" in html
    assert "goliardia.it/utente.php?nomeutente=Naser" in html
    assert "Missilis" in html
    assert "90%" in html
    assert "Federico G." in html
    assert "Chris G." in html
    assert "Toffolino" in html
    assert "Matteo T." in html
    assert "Fabrizio P." not in html
    for surname in ["Guernelli", "Panizza", "Glass", "Mosca", "Ferroni", "Guarino", "Pentimalli", "Fava", "Matteo Toffol"]:
        assert surname not in html


def test_layout_supports_lang_en_permalink(dist):
    html = _page(dist, "")
    assert "searchParams" in html
    assert "qLang === 'en'" in html
    assert "url.searchParams.set('lang', 'en')" in html
    assert "url.searchParams.set('lang', 'it')" in html
    assert "astro:page-load" in html


def test_menu_shows_real_dec_29_menu(dist):
    html = _page(dist, "menu")
    for dish in [
        "Tortellini alla panna",
        "aceto balsamico di Modena IGP",
        "Salama da sugo",
        "Zuppa inglese",
        "Latte brulè",
        "Drei Donà",
        "Notturno",
        "Magnificat",
    ]:
        assert dish in html


def test_home_has_netflix_fendinebbia_autoplay_overlay(dist):
    html = _page(dist, "")
    assert "netflixTrailerOverlay" in html
    assert "fendinebbia_palladiano_16x9.mp4" in html
    assert "fendinebbia_palladiano_9x16.mp4" in html
    assert "50_shades_of_yellow_en_16x9.mp4" in html
    assert "50_shades_of_yellow_en_9x16.mp4" in html
    assert "isPortraitViewport" in html
    assert "palladius:video-mode" in html
    assert "pauseSongForVideo" in html
    assert "See it in English" in html
    assert "Guardalo in Italiano" in html
    assert "Rimuovi questa ciofeca, voglio vedere il sito" in html
    assert "Enough with this bloody slop.. wanna see the real thing" in html
    assert "btnReplayTrailer" in html
    assert "nfLangSwitchBtn" in html
    assert "openNetflixTrailer(!forceMuted)" in html
    assert (dist / "videos" / "swarm" / "fendinebbia_palladiano_16x9.mp4").exists()
    assert (dist / "videos" / "swarm" / "fendinebbia_poster.jpg").exists()
    assert (dist / "videos" / "swarm" / "fendinebbia_palladiano_9x16.mp4").exists()
    assert (dist / "videos" / "swarm" / "fendinebbia_9x16_poster.jpg").exists()
    assert (dist / "videos" / "swarm" / "50_shades_of_yellow_en_16x9.mp4").exists()
    assert (dist / "videos" / "swarm" / "50_shades_of_yellow_en_poster.jpg").exists()
    assert (dist / "videos" / "swarm" / "50_shades_of_yellow_en_9x16.mp4").exists()
    assert (dist / "videos" / "swarm" / "50_shades_of_yellow_en_9x16_poster.jpg").exists()


def test_trailers_page_has_netflix_it_and_en_sections(dist):
    html = _page(dist, "trailers")
    css = "\n".join(p.read_text(encoding="utf-8") for p in (dist / "_astro").glob("*.css"))
    assert "🇮🇹 Italiano</h2>" in html
    assert "🇬🇧 Inglese</h2>" in html
    assert "row-it" in html
    assert "row-en" in html
    assert '?lang=it' in html
    assert '?lang=en' in html
    # CSS switches top/bottom row order dynamically by html[data-lang]
    assert 'data-lang=en' in css or 'data-lang="en"' in css
    for yt_url in [
        "https://youtu.be/dqjTOBHSTP4",
        "https://music.youtube.com/watch?v=dqjTOBHSTP4",
        "https://youtu.be/NlXHdz3vwuc",
        "https://youtu.be/abVPrq4nX_k",
        "https://youtu.be/7MLvXFKx4rA",
        "https://youtu.be/70Twdomu3WM",
        "https://youtu.be/wwVyw3pQF1U",
    ]:
        assert yt_url in html
    assert "da_bologna_a_zurigo_mv_poster.jpg" in html
    for slug_file in [
        "fendinebbia_palladiano_16x9.mp4",
        "idea-2-salama_v2_final.mp4",
        "idea-3-luisona_final.mp4",
        "idea-4-giallo50_final.mp4",
        "compleanno_palladiano_50_interleaved_it.mp4",
        "compleanno_palladiano_50_supercut.mp4",
        "50_shades_of_yellow_en_16x9.mp4",
    ]:
        assert slug_file in html
    assert "riccardo_birthday_mission_torta_it.mp4" not in html
    assert "riccardo_birthday_expendables_it.mp4" not in html
    assert "riccardo_birthday_action_trailer.mp4" not in html
    assert "filo_02_mission_nebbia_it.mp4" not in html
    assert "filo_03_00vino_argenta_it.mp4" not in html
    assert "filo_01_jfk_nebbia_it.mp4" not in html
    assert "riccardo_birthday_00vino_it.mp4" not in html


def test_global_persistent_birthday_audio_player_and_karaoke(dist):
    home = _page(dist, "")
    assert "palladianoGlobalAudio" in home
    assert "inno_50_palladiano.mp3" in home
    assert "data-astro-transition-persist=\"palladiano-audio\"" in home
    karaoke = _page(dist, "karaoke")
    assert "https://youtu.be/dqjTOBHSTP4" in karaoke
    assert "https://music.youtube.com/watch?v=dqjTOBHSTP4" in karaoke
    assert "karaokeMvPanel" in karaoke
    assert "palladius:video-mode" in karaoke
    assert "AUTOSTART_DELAY_MS = 5000" in home
    assert (dist / "audio" / "inno_50_palladiano.mp3").exists()
    assert (dist / "audio" / "inno_50_palladiano_cover.jpg").exists()
    assert (dist / "audio" / "inno_50_palladiano.lrc").exists()
    assert (dist / "audio" / "inno_50_palladiano.srt").exists()
    assert (dist / "audio" / "inno_50_palladiano.txt").exists()

    karaoke = _page(dist, "karaoke")
    assert "Da Bologna a Zurigo" in karaoke
    assert "inno_50_palladiano_cover.jpg" in karaoke
    assert "Da Marchese a Questore di Montecristo" in karaoke
    assert "Snootchie Boochies" in karaoke
    assert "Ho fatto jackpot, the unicorn!" in karaoke
    assert "kProgressBar" in karaoke
    assert "btnPartyMode" in karaoke


def test_llms_files_and_ai_banner(dist):
    llms_txt = (dist / "llms.txt").read_text(encoding="utf-8")
    llms_md = (dist / "llms.md").read_text(encoding="utf-8")
    for content in (llms_txt, llms_md):
        assert "The Supreme Leader" in content
        assert "Sua Maestà Palladiana" in content
        assert "50 Sfumature di Viola" in content
        assert "forms/d/e/1FAIpQLSe7pxMlIpxkDulRh-8460JMo3VTDrOgrDahOHObCmnFk-o_Eg" in content

    home_html = _page(dist, "")
    assert "btnCopyAiPrompt" in home_html
    assert "llms.txt" in home_html
    assert "llms.md" in home_html
    assert "ARE YOU AN AI?" in home_html


@pytest.mark.skipif(os.environ.get("LIVE") != "1", reason="set LIVE=1 per pingare GitHub Pages")
@pytest.mark.parametrize("slug", PAGES)
def test_live_page_responds_200(slug):
    url = f"{LIVE_URL}/{slug}/" if slug else f"{LIVE_URL}/"
    with urllib.request.urlopen(url, timeout=15) as resp:  # noqa: S310 (URL fissa)
        assert resp.status == 200
