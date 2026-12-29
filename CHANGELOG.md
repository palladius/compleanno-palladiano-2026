# Changelog 📝✨

## [1.5.6] - 2026-12-29
### Added & Changed 🍽️🎉
- **Nuove conferme cena D-Day (`src/data/rsvp_deltas.csv`, `src/data/verbal_guests.csv`, `src/data/invitati.csv`, `src/data/fomo.json`, `src/data/guests.json`):**
  - Promosso **`Maurizio G. (Fraffo)`** (`maybe` → `confirmed`, `+1` solo cena, `0` letti, WA `14:48`).
  - Promosso **`Levriero + 1`** (`+2` solo cena, `0` letti, da Bologna, WA `16:58` / comando Ricc `17:07`).

## [1.5.5] - 2026-12-29
### Changed 🛏️🔄
- **Pernottamenti finali D-Day (`src/data/beds.json`):** aggiunta camera **`BNB2-D1`** in Tenuta Garusola per **`Riccardo B. (Ridge) + 1`** (`31` letti confermati totali: `21` Ai Dossi + `10` Garusola) e nota Jasmin su `DOSSI-P3` (`Davide Caipirinha`, singola bagno in comune).
- **Resync finale D-Day** di Form e foglio condiviso `Macchine`.

## [1.5.4] - 2026-12-29
### Added & Changed 🛏️🚗🎉
- **Nuove conferme D-Day (`src/data/verbal_guests.csv`, `src/data/invitati.csv`, `src/data/beds.json`, `src/data/guests.json`, `src/data/fomo.json`)**:
  - Promosso **`Matteo T. (Toffolino) + 1`** a confermato (`+2`, `100%`), assegnata camera **`DOSSI-T3`** (`29→30/12`, 2 posti) ad Ai Dossi e promossa **`Auto 10`** (Villafranca VR) a **`Confermata 2/5` (`3` liberi)** sul foglio condiviso `Macchine` (`src/data/cars.json`, `src/data/macchine.csv`).
  - Aggiunto **`Davide (Caipirinha)`** da Lissone (MB) (`+1`, `100%`), assegnata camera **`DOSSI-P3`** (`29→30/12`, 1 posto) ad Ai Dossi.
- **UI & Test (`src/pages/invitati.astro`, `scripts/test_crunch_csv.py`)**:
  - Abilitata la visualizzazione dei badge `+1` / `plus_ones` anche per le card verbali/chat su `/invitati`.
  - Aggiornati i test offline di `crunch_csv.py` per `Toffolino + 1` e `Davide (Caipirinha)`.

## [1.5.3] - 2026-12-28
### Changed & Fixed 🚗🛏️🍽️
- **Forfait e nuovi RSVP sincronizzati (`src/data/rsvp_deltas.csv`, `src/data/invitati.csv`, `src/data/nicknames.csv`, `src/data/fomo.json`, `src/data/guests.json`)**:
  - Registrati i 3 forfait dal Form via delta ledger (senza toccare Sheet 1): `Simone P.` (febbre), `Daniel R.` (treni/rientro 15:30 del 30/12) e `Laura S. G.` / `Lalla Gherardi` (malessere, `-1` no carne).
  - Aggiornato `invitati.csv` con i forfait WA (`Pier Paolo M.`, `Soumaya`, `Simone P.`, `Valentina F.`, `Daniel R.`) e la conferma di `Marco B. (Pota) + Sara` da Bologna.
  - Sincronizzati i nuovi RSVP Form del 26–28/12: `IL DAVE` (deduplicato tramite `nicknames.csv`), `Enrico C. +1` (Bologna, allergia nocciole) e `Marco B. + Sara` (Bologna, Sara no carne ma selvaggina e pesce sì).
- **Fix `scripts/crunch_csv.py` + nuovi test (`scripts/test_crunch_csv.py`)**:
  - Parsing corretto di `"3 o piu (Famiglia / Bambini)"` (`Paolo P.` e `Nicola G.` conteggiati 4 invece di 3).
  - Filtro diete applicato solo a confermati/forse (scartando declinati come `Antonella T.` celiaca -> `celiaci: 0` e placeholder `-`/`no`/`none`), preservando note miste come quella di `Sara`.
- **Camere (`src/data/beds.json`) & test (`scripts/letti.py`)**:
  - Promossa `Irene G. (La Flaca)` in `DOSSI-T2` a confermata; liberate `DOSSI-T3` (ex `Daniel R.`) e `DOSSI-P3` (ex `Simone P.`); aggiornato `Nicola G.` (`27→30`) e capienza reale Tenuta Garusola (`12`).
  - Riallineato `Erin` in `DOSSI-P2` in `DEFAULT_ROOMS` (`scripts/letti.py`) così `scripts/test_letti.py` è 100% verde.
- **Foglio condiviso Macchine (`1jr_2bvt...`) + sync (`scripts/sync_cars.py`, `src/data/cars.json`, `src/data/macchine.csv`, `scripts/test_cars.py`)**:
  - Rimossa `Pachera | Verona`, aggiunta `Auto 11` (`Luca Fr.`, La Spezia → Ai Dossi → Milano), confermata `Auto 9` (`Luca Fe.` in auto), aggiornata `Auto 6` (`Spadino` da solo), completata `Auto 12` (`Nicola G.` da Campobasso, aggiunto hub `Campobasso` e anonimizzazione `Nicola Guglielmi`).

## [1.5.2] - 2026-12-26
### Changed 🎬🎵
- **Videoclip Ufficiale 50° — Final Director's Cut (`v6`) su YouTube (`https://youtu.be/dqjTOBHSTP4`) e YouTube Music (`https://music.youtube.com/watch?v=dqjTOBHSTP4`)**:
  - Posizionato su `/trailers` (`src/pages/trailers.astro`) in una sezione dedicata **sotto** ai trailer del compleanno (con chip `▶ YT` e `🎵 YTM`), lasciando in cima il *Director's Cut Alternato* e *Fendinebbia Palladiano*.
  - Aggiornato anche il pannello Videoclip Ufficiale su `/karaoke` (`src/pages/karaoke.astro`) con link diretto sia a YouTube che a YouTube Music.

## [1.5.1] - 2026-12-26
### Added 🎬🎤
- **Videoclip Ufficiale 50° (`Da Bologna a Zurigo`, Director's Cut v4) su YouTube (`https://youtu.be/J2iB3hRf-f8`) & integrato nel sito**:
  - Aggiunto in evidenza nella sezione `/trailers` (`src/pages/trailers.astro`) con poster 16:9 (`public/videos/swarm/da_bologna_a_zurigo_mv_poster.jpg`), player lightbox YouTube e chip `▶ YT`.
  - Integrato in `/karaoke` (`src/pages/karaoke.astro`) con pannello Videoclip Ufficiale richiudibile e mutua esclusione audio tramite bus `palladius:video-mode` (aprendo il videoclip si mette in pausa l'MP3 karaoke e viceversa).

## [1.5.0] - 2026-12-25
### Added & Fixed 📱🎬🎵
- **Autoplay Homepage reattivo `9:16` vs `16:9` (`src/pages/index.astro`, `public/videos/swarm/`)**:
  - Rileva automaticamente il rapporto viewport del client (`window.innerHeight > window.innerWidth`): su mobile verticale serve la versione **`9:16`** di *Fendinebbia Palladiano* (IT) e *50 Shades of Yellow* (EN), su mobile orizzontale e desktop serve **`16:9`**, con switch fluido su rotazione schermo (`resize`/`orientationchange`) e bottoni lingua IT/EN in alto a destra e nel dock.
- **Esclusione mutua blindata tra Inno 50° e Video (`src/components/BirthdayAudioPlayer.astro`, `src/pages/index.astro`, `src/pages/trailers.astro`)**:
  - Introdotto il bus eventi `palladius:video-mode` + controllo race-condition su apertura trailer + listener su `play`, `volumechange` (unmute) e `MutationObserver` su `#netflixTrailerOverlay` e `#trailerLightbox` (inclusi gli iframe YouTube `#Shorts`): se parte o è aperto un video la canzone sta ferma e non sovrappone mai; la canzone parte solo in modalità non-video (e se l'utente preme manualmente Play sulla canzone, mette in pausa eventuali video attivi).

## [1.4.9] - 2026-12-25
### Changed 🎬
- Tolto il link da `/trailers` a *«00Vino — Licenza di Brindare»* (4/10, tenuto archiviato nel repo in `public/videos/trailer_50/riccardo_birthday_00vino_it.mp4` senza esporlo sul sito).

## [1.4.8] - 2026-12-24
### Removed 🗑️🎬
- Rimosso dal sito (`/trailers`) e da git anche *«Filo: JFK nella Nebbia»* (`filo_01_jfk_nebbia_it.mp4` + poster) — altri ~16 MB risparmiati.

## [1.4.7] - 2026-12-24
### Removed 🗑️🎬
- Rimosso dal sito (`/trailers`) e da git anche *«Filo: 00Vino Argenta»* (`filo_03_00vino_argenta_it.mp4` + poster) — altri ~12 MB risparmiati.

## [1.4.6] - 2026-12-24
### Removed 🗑️🎬
- Rimossi dal sito (`/trailers`) e da git anche *«Action Birthday Trailer»* (`riccardo_birthday_action_trailer.mp4` + poster) e *«Filo: Mission Nebbia»* (`filo_02_mission_nebbia_it.mp4` + poster) — altri ~31 MB risparmiati.

## [1.4.5] - 2026-12-24
### Removed 🗑️🎬
- Rimossi dal sito (`/trailers`) e da git i 2 vecchi video scartati *«Mission: Torta»* (`riccardo_birthday_mission_torta_it.mp4` + poster) e *«The Expendables del 50°»* (`riccardo_birthday_expendables_it.mp4` + poster) — ~43 MB risparmiati.

## [1.4.4] - 2026-12-24
### Added & Fixed 🎬🌐🍽️
- **Querystring `?lang=it` / `?lang=en` persistente nel selettore lingua in alto (`src/layouts/Layout.astro`)**:
  - Cliccare `🇮🇹` o `🇬🇧` aggiorna sempre esplicitamente `?lang=it` / `?lang=en` nella barra URL, propaga `?lang=` sui link di navigazione interni e si riaggancia pulitamente su ogni transizione Astro (`astro:page-load` + `popstate`).
- **Pagina `/trailers` ordinata dinamicamente per lingua + tutti gli 11 link YouTube (`src/pages/trailers.astro`)**:
  - La lingua scelta (`?lang=it` o `?lang=en`) viene mostrata **in cima** (con badge evidenza) e l'altra lingua **in basso**, invertendosi istantaneamente al cambio lingua in alto o dalle pillole `?lang=it` / `?lang=en`.
  - Aggiunti tutti gli **11 link YouTube verificati** (inclusi i 4 verticali `9:16` `#Shorts` e il Supercut da 2:00) con chip `▶ YT` sulle card e player YouTube integrato nel lightbox.
- **Menu Ufficiale Reale 29.12.2026 (`src/pages/menu.astro`, `docs/COMPLEANNO4AGENTS.md`, `public/COMPLEANNO4AGENTS.md`)**:
  - Aggiornato lo spoiler del menu reale con Tortellini alla panna, Ravioli ricotta e spinaci al balsamico di Modena IGP, Tagliatelle al ragù rosso di funghi, Cotechino & Salama da sugo con patate schiacciate, Grigliata mista, Zuppa inglese (*zopa ingleisa!*) e Latte brulè.
- **Test di regressione (`scripts/test_pages.py`)**: verificati `?lang=it`/`?lang=en`, riordino CSS `.row-it`/`.row-en`, link YouTube e piatti del menu reale.

## [1.4.3] - 2026-12-23
### Added 🎬🇬🇧🇮🇹
- **Pulsante bidirezionale «🇬🇧 See it in English» / «🇮🇹 Guardalo in Italiano» nel dock del trailer (`src/pages/index.astro`, `src/layouts/Layout.astro`)**:
  - Nel Cinema Action Dock del player Netflix è ora sempre visibile il bottone dedicato per guardare l'altra versione del trailer (**🇬🇧 See it in English** quando è in riproduzione il video italiano, **🇮🇹 Guardalo in Italiano** quando è in riproduzione il video inglese), sincronizzato con il bottone rapido in topbar e con l'evento `palladius:langchange` (supportati anche `?trailer=it` / `?trailer=en`).

## [1.4.2] - 2026-12-23
### Fixed 🎤🔧
- **Fix Karaoke su caricamento diretto (`/karaoke/`) & E2E Playwright (`src/layouts/Layout.astro`, `src/pages/karaoke.astro`, `src/components/BirthdayAudioPlayer.astro`, `scripts/test_karaoke_playwright.py`)**:
  - Spostato `<BirthdayAudioPlayer />` prima di `<slot />` nel `<body>` di `Layout.astro` (prima `#palladianoGlobalAudio` veniva parsato *dopo* lo script inline di `/karaoke/`, che usciva senza agganciare i listener su hard load).
  - Aggiunto `data-astro-rerun`, hook `DOMContentLoaded` + `astro:page-load`, supporto `click` + `pointerdown` sulla barra di scrubbing e stage compatto (`46vh`).
  - Aggiunto e verificato test E2E reale in Chromium (`scripts/test_karaoke_playwright.py`): Play/Pausa, click su strofe, pillole sezioni, barra scrubbing, `←`/`→`/`Spazio`, Party Mode e continuità audio senza reset su `/karaoke/ → /programma/ → /karaoke/`.

## [1.4.1] - 2026-12-23
### Added 🎨💿
- **Copertina Album 1:1 (Nano Banana 3 + Character Consistency) & MP3 YT Music-ready (`public/audio/inno_50_palladiano_cover.jpg`, `public/audio/inno_50_palladiano.mp3`)**:
  - Generata copertina album quadrata 1:1 con Riccardo in giallo oro, calice d'Amarone, Puffin con occhiali, Due Torri di Bologna, lanterne di Dublino e Lago di Zurigo.
  - Embeddata come `APIC` Type 3 (Front Cover) nell'MP3 insieme a tutti i tag ID3v2.3 completi per **YouTube Music** (`TIT2`, `TPE1`, `TPE2`, `TALB`, `TRCK`, `TDRC`, `TCON`, `USLT` lyrics pulite, `SYLT` 38 righe sincronizzate, `COMM`, `APIC` Type 8 artist).
  - Integrata nella hero di `/karaoke/` (con pillole di salto rapido alle sezioni e bottone download MP3 YT Music) e come miniatura nel mini-player persistente.

## [1.4.0] - 2026-12-23
### Added 🎵🎤
- **Inno Ufficiale del 50° in sottofondo continuo tra tutte le pagine (`src/components/BirthdayAudioPlayer.astro`, `src/layouts/Layout.astro`, `public/audio/inno_50_palladiano.mp3`)**:
  - Integrata la canzone finale *«Da Bologna a Zurigo (Montecristo & Fittone)»* (generata e rifinita con Google **Lyria 4** 48 kHz stereo).
  - **Riproduzione continua senza interruzioni** cambiando pagina grazie ad Astro `<ViewTransitions />` + `transition:persist="palladiano-audio"`.
  - **Partenza automatica con ritardo di 5 secondi** su qualsiasi pagina aperta, con gestione intelligente dell'autoplay policy dei browser (sblocco automatico al primo tap/click + pulse visivo sul pulsante Play) e pausa automatica quando l'overlay Netflix o un video su `/trailers` è in riproduzione.
- **Pagina `/karaoke/` sincronizzata (`src/pages/karaoke.astro`, `src/data/karaokeLyrics.ts`, `public/audio/inno_50_palladiano.{lrc,srt,txt}`)**:
  - Teleprompter sincronizzato con Whisper collegato allo stesso `<audio>` persistente (zero doppi flussi audio!), righe cliccabili, barra di scrubbing cliccabile (REW/FF), scorciatoie tastiera (`Spazio`, `←`/`→` ±5s), **Modalità Schermo Festa / TV** e download `.mp3/.lrc/.srt/.txt`.
- **ViewTransitions compatibility & tests**: Aggiornati `CircularProgress.astro`, `map.astro` e `programma.astro` per inizializzazione sicura con navigazione SPA, aggiornato `COMPLEANNO4AGENTS.md` (preservando il canary dress-code Viola) e aggiunti test TDD in `scripts/test_pages.py`.

## [1.3.9] - 2026-12-22
### Added 🍿
- **Pagina `/trailers/` stile Netflix (`src/pages/trailers.astro`)**: Galleria minimalista (*less is more*: solo video 16:9 + titolo, zero descrizioni) divisa in due `<h2>` (**🇮🇹 Italiano** con 12 trailer e **🇬🇧 Inglese** con 2 trailer), anteprima silenziosa al passaggio del mouse e lightbox 16:9 con audio al click. Link aggiunti nel drawer e footer (`src/layouts/Layout.astro`) + test TDD (`scripts/test_pages.py`).

## [1.3.8] - 2026-12-22
### Added 🇬🇧
- **Trailer Netflix bilingue IT / EN (`src/pages/index.astro`, `public/videos/swarm/50_shades_of_yellow_en_16x9.mp4`)**: Quando il sito è in inglese (`?lang=en` o toggle `🇬🇧`), l'overlay Netflix riproduce automaticamente **«50 Shades of Yellow — International Edition»** (`idea-5-english_final.mp4`), mentre in italiano riproduce **«Fendinebbia Palladiano»**. Aggiunto anche il pulsante rapido `🇬🇧 EN / 🇮🇹 IT` nella barra superiore del player per cambiare lingua e trailer live.

## [1.3.7] - 2026-12-22
### Changed 🔊
- **Netflix Trailer Autoplay con `audio=true` di default (`src/pages/index.astro`)**: Il trailer *Fendinebbia Palladiano* ora tenta subito la riproduzione con audio attivo (`muted=false`, override con `?audio=0` / `?muted=1`) e fa fallback istantaneo a `muted` solo se il browser blocca l'autoplay sonoro (`NotAllowedError`), evitando che il video resti bloccato.

## [1.3.6] - 2026-12-22
### Changed 🎙️
- **Audio & sottotitoli *La Salama da Sugo* (`video/swarm/`)**: Sostituito il VO di Scena 2 con «Ma va a caghèr!» (accento grave aperto sulla `è`, zero *"cagar"*) + «sua maestà, la salama da sugo!» (pronuncia pulita #1) e rigenerati `idea-2-salama_v2_final.mp4`, `idea-2-salama_v2_vertical_9x16.mp4` (con sottotitolo aggiornato) e `compleanno_palladiano_50_interleaved_it.mp4`.

## [1.3.5] - 2026-12-22
### Added 🚀
- 🎬 **Swarm AI Birthday Video Collection (`video/swarm/`)**: Aggiunti tutti gli 11 video finali in italiano e inglese (`16:9` + `9:16`), inclusi il *Director's Cut Alternato*, i 2 video in inglese (*50 Shades of Yellow*), *La Salama da Sugo v2* (con menu ufficiale del 29.12.2026, scritta corretta `LA SALAMA DA SUGO` e `"e par finir, zopa ingleisa!"`), *Fendinebbia Palladiano*, *La Luisona del '76* e *50 Sfumature di Giallo — Il Trailer*.
- 🍿 **Trailer Autoplay in Homepage (`src/pages/index.astro`, `public/videos/swarm/`)**: Integrato l'overlay Netflix-style 16:9 per *Fendinebbia Palladiano* con poster e test di regressione (`scripts/test_pages.py`).
- 🧹 **`.gitignore`**: Ignorata la cartella di lavoro locale `video-studio/` (gli MP4 finali restano versionati in `video/swarm/`).

## [1.3.4] - 2026-12-11
### Added 🚀
- 👗 **Dress Code Giallo in Homepage (`src/pages/index.astro`)**: Aggiunto il box ufficiale «Dress Code: Qualcosa di Giallo! 💛 (50 Sfumature di Giallo)» nel blocco meta sotto l'hero principale con link alla pagina `/giallo`.
- ❓ **FAQ Dress Code (`src/pages/faq.astro`)**: Aggiunta la FAQ #5 «C'è un dress code? Come mi devo vestire?» chiarendo che basta un dettaglio giallo (maglione, cravatta, sciarpa o calzini) per le foto leggendarie di gruppo.

## [1.3.4] - 2026-12-08
### Added 🚀
- 📋 **Aggiornamento Invitati (`CAFONAZZI` & `src/data/invitati.csv`)**:
  - Aggiunti tra gli assenti (`❌ NON CI SONO`): **Natalie D.** (0%), **Matteo T.** (10% / 90% NO da Svizzera, da nota vocale WhatsApp) e **Domenico S.** (0%, Goliardia Torino).
- 🎉 **Sync Form RSVP (`34 -> 36` risposte, `45` ospiti confermati)**:
  - Nuovo confermato da Bologna: **Davide V.** (+1 posto a tavola, `Bologna: 9`).
  - Sincronizzato soprannome `Naser` e hashtag su `Federico G.` da `MASTER_INVITATI`.

### Fixed 🐛
- 🛡️ **Multi-host sync in `scripts/invitati.py`**: `load_people()` ora preserva anche eventuali righe già committate in `src/data/invitati.csv` quando `private/invitati_full.csv` (gitignored) non è ancora presente sulla macchina corrente, evitando perdite di righe tra host diversi (+ unit test in `scripts/test_invitati.py`).

## [1.3.3] - 2026-11-18
### Added 🚀
- 💛 **Le 3 Card d'Oro in Home Page (`/#manifesto`), FAQ (`/faq`) e Invitati (`/invitati`)**:
  1. **🥂 Vieni a Cena (o Passa per un Saluto!):** invito caldo a partecipare alla cena, o a passare per un brindisi all'aperitivo (18:00) / Luisona & Rock '80 (21:45) per chi abita vicino.
  2. **🎁 Regali? «DAVVERO, NON SERVE!»:** messaggio chiaro in Home, FAQ (`#regali`) e `/invitati` + il sogno di invitare finalmente tutti gli amici vicini e lontani dopo il matrimonio a numero strettissimo.
  3. **📸 Se NON puoi venire — Foto & Video-Ricordo su Google Photos:** link diretto all'album condiviso (`https://photos.app.goo.gl/Et6YYn91dYCkNxH36`) per caricare una foto/video insieme + un video-selfie da 2–3 minuti su come ci siamo conosciuti o un episodio esilarante (*"Parolacce ben accette! 🤬"*).
- ⚠️ **Avviso Posto Letto NON Garantito (`/#rsvp` e `/dormire`):** specificato chiaramente sopra il modulo RSVP e nella pagina Dormire che il posto letto gratuito è soggetto a disponibilità e priorità di distanza e non è automaticamente garantito.

## [1.3.2] - 2026-11-18
### Changed 🔄
- 🛏️ **Card `/letti` compatte**: titolo = tipologia + posti (`Matrimoniale (2)`, `Piazza e Mezzo (2)`), occupanti in una riga minima (`Riccardo+3` nucleo, `Paolo+Diana+2` partner+figli, `Fabio + Luca` amici), **niente più date `29→30/12` di default** (solo deviazioni: `🌙 dal 28` o `dal 28: Fabio`). Nuove funzioni pure testate in `scripts/letti.py`: `short_room_type`, `compact_occupants`, `stay_label`, `stay_notes`; `beds.json` espone `short_type`, `compact_label`, `stay_notes`, `occupants[].stay_label`. Grid 190px, status a pallino.
- 🚗 **Nomi auto senza slop** in `cars.json`/`macchine.csv`: da `Auto 1 - Swiss Express (Palladius)` a **`Zurigo · Riccardo C. · 1 libero`** (partenza · autista · posti liberi), tag = stato + occupazione (`🟢 Confermata · 4/5`), note con passeggeri/percorso reali, autisti e testi mappa in `Nome C.` (zero cognomi interi).
- 🧪 **Nuove suite TDD**: `scripts/test_pages.py` (builda `dist/`, verifica che le 7 pagine esistano e contengano indirizzo Argenta, data, link WhatsApp/Telegram, etichette compatte, niente `Conselice`/cognomi; `LIVE=1` o `just test-live` pinga GitHub Pages) e `scripts/test_cars.py` (formato nomi, posti liberi coerenti col CSV, niente cognomi). `just test` ora lancia 80 test.

## [1.3.1] - 2026-11-18
### Added 🚀
- 🪄 **Integrazione Live col «Trix Magico Ragionato» (`1bJ5Ae1zAyR9NfkM9BUQIo6JBO8Pp0uxKGX0tiZlangM`)**:
  - `scripts/letti.py` e `src/pages/letti.astro` ora sincronizzano in tempo reale il tab **`Dormire`** (`gid=1336798003`) con l'inventario reale delle **3 strutture** estratto dalla chat ZapFast con Jasmin (`10/11/2026`):
    1. **🍽️ Ristorante Ai Dossi** (`0 m • Di fronte`, `Via 8 Settembre 1944, 28`, tel. `0532 856241`, `aidossi.it/albergo.html`, 12 camere = 25–29 posti): **5 Triple 2+1** (`1 matr + 1 sing`), **3 Matrimoniali**, **4 a 1 Piazza e Mezzo** (`DOSSI-T1..T5`, `DOSSI-M1..M3`, `DOSSI-P1..P4`).
    2. **🏡 B&B 1 • Filo — B&B Agli Ulivi** (`~650 m • 1 min auto / 8 min a piedi`, `Via Maria Margotti, 138`, tel. `+39 370 316 8245`, `hotelsemiliaromagna.net`, 3 camere = 6 posti): **3 Matrimoniali trasformabili in Doppie a letti separati** (`BNB1-1..BNB1-3`).
    3. **🌾 B&B 2 • Tenuta Garusola** (`~1,8 km • 3 min auto`, `Via Garusola, 3`, tel. `0532 806092`, `tenutagarusola.it`, 1 Appartamento + 10 camere = ~24+ posti): **1 Appartamento** (`BNB2-APP`) + **10 camere** (`BNB2-C01..10`).
    4. **🏨 Albergo di Argenta • Hotel Centrale** (`~13 km • 15 min auto lungo SP48`, `Via Gustavo Bianchi, 1/D – Argenta`, tel. `0532 852694`, `ARG-01..05`): aggiunto come 4ª struttura di backup di sicurezza sia su `/letti` sia nel tab `Dormire`.
  - `scripts/invitati.py` ora sincronizza in scrittura il tab **`CAFONAZZI`** (`gid=1636741351`) con la provenance strutturata (`WhatsApp :: jid=... :: ts=...`).
  - Refactoring del tab **[`MASTER_INVITATI`](https://docs.google.com/spreadsheets/d/1bJ5Ae1zAyR9NfkM9BUQIo6JBO8Pp0uxKGX0tiZlangM/edit?gid=96911294#gid=96911294)** (`gid=96911294`, 43 righe totali: `F-01..F-26` + `C-01..C-17`): la vecchia colonna C (`Nome e Cognome`) è stata divisa nelle 3 colonne **`Nome`** (Col C), **`Cognome`** (Col D) e **`Soprannome`** (Col E), mantenendo **`Accompagnatori`** (Col F, i `+1`) invariata e allineando la colonna **`Camera / Alloggio`** alle stanze `DOSSI-T1..T5`, `DOSSI-M1..M3`, `DOSSI-P1`.
  - Aggiornati i tab **`MASTER_INVITATI`** (`gid=96911294`) e **`TRIX_RAGIONATO`** (`gid=408174229`) con **Max Mura** (`🔴 No`, 0%), **Garga / Alessandro Gamba** (`🔴 Quasi sicuro No`, 10%), **Fabrizio Guidi / Bicio** (`🔴 No`, 0% — Indonesia), **Riccardo Rossi / Bocia** (`🟠 Passa a bere`, 20%), **Andrea Mosca** (`🟢 Sì`, 90%), **Davide Scheda / IL Dave** (`🟠 50%`) e **Nicola + 3 🐶** (`🟢 Presenti`, 4 pax, 4 letti, richiesta dog-friendly).

## [1.3.0] - 2026-11-18
### Added 🚀
- 🛏️ **Pagina Piano Letti & Camere (`/letti`, `scripts/letti.py`, `src/data/beds.json`)**:
  - Nuovo planner pubblico privacy-safe (`Nome C.` + soprannomi, zero email/cognomi) con filtro per struttura (**Ristorante Ai Dossi**, **B&B**, **Garusiola**) e per notte (**28 Dic** vs **29 Dic**).
  - Tool CLI `scripts/letti.py` (`just letti`, `just letti-sync`, `just letti-seed`, `just letti-email`) con generazione automatica della bozza email per Jasmin (`private/email_jasmin.md`) e 5 unit test in `scripts/test_letti.py`.
- 🥂 **Restyling Sinottico `/invitati` (`webapp-that-riccardo-likes`)**:
  - Tabella sinottica compatta (righe 31px, icone SVG monocromatiche, zebra-striping, `tabular-nums`), `#hashtag` cliccabili (`#goliardia`, `#bologna`, `#svizzera`, `#karaoke`, `#famiglia`, ...), segmented control per stato, switch booleani (`+1 / Famiglia`, `Solo Nickname`), modale L3 al click e persistenza stato via URL query string + `localStorage`.
- 🎉 **Sync Form RSVP (26 risposte totali, 34 confermati) & Aggiornamenti ZapFast**:
  - Aggiunti i 3 nuovi confermati bolognesi su `/invitati` e `src/data/fomo.json`: **Francesco C.** (+1), **Carlo P.** (+1) e **Massimiliano G.** (1 posto letto).
  - Aggiornato lo stato di **Andrea D. A.** (ora in "Non riesco a venire").
  - Aggiornati da WhatsApp (via ZapFast) in `src/data/invitati.csv` / `private/invitati_full.csv`: **Max Mura** (`❌ NON CI SONO`, 0%) e **«Garga» (Alessandro Gamba)** (`❌ NON CI SONO`, 10% — quasi sicuro no da Torino).

### Changed 🔄
- 🔒 **`src/data/invitati.csv` pubblico ora usa `Nome C.`** (iniziale del cognome) al posto del solo nome quando manca il soprannome (`Antonella T.`, `Matteo A.`), allineato allo standard privacy di `/invitati`. Nuova `public_label()` in `scripts/invitati.py` + test.
- 🗣️ Aggiornamenti a voce del 18/11: **Matteo A.** (❌ NON CI SONO, gruppo *Argenta / Estero*), **Antonella T.** (✅, *Argenta*), **Davide S.** (⏳, *Argenta*, nota: Riccardo non sa chi sia).

### Fixed 🐛
- 📍 **Indirizzo Ai Dossi corretto** (grazie Ridge!): era `Via Dossi 1, 48017 Conselice (RA)`, ora **Via 8 Settembre 1944, 28 – 44011 Argenta (FE)** in `src/data/cars.json`, `src/data/macchine.csv`, etichette/pill di `/map` (Destinazione FE) e nuova riga indirizzo + ☎️ `0532 856241` nella card hotel di `/dormire`.
- 🔗 **Fix 404 su `/invitati` e `/letti` su GitHub Pages**: Tracciati in Git tutti i file pagina e dati (`src/pages/invitati.astro`, `src/pages/letti.astro`, `src/data/guests.json`, `src/data/beds.json`, `src/data/invitati.csv`, `src/data/nicknames.csv`, `src/data/verbal_guests.csv`, `public/images/amici_cretini_bologna.jpg`, `scripts/invitati.py`, `scripts/letti.py`) che erano rimasti untracked nel commit precedente.

## [1.2.2] - 2026-10-15
### Added 🚀
- 📸🍻 **L'Annuncio Fotografico degli Amici «Cretini» (`/invitati#annuncio-cretini`)**:
  - Aggiunta la foto ufficiale (`public/images/amici_cretini_bologna.jpg`) con lightbox ingrandibile e mappa della tavolata divisa nei due lati:
    - **Lato Sinistro (da sx):** `1. «Cipolla»`, `2. «Paccorabanne»`, `3. «Levriero»`.
    - **Lato Destro (da dietro a dx):** `4. «Fraffo» (Maurizio G.)`, `5. «Naser»`, `6. «Aladano» (Andrea L.)`.
  - Aggiornati `src/data/nicknames.csv`, `src/data/verbal_guests.csv`, `src/data/invitati.csv`, `src/data/guests.json` e `Justfile` (`invitati-seed-goliardia`) con i nomi reali (`Maurizio Guerra` / `Andrea Lado`, abbreviati in `Maurizio G.` / `Andrea L.` sul sito pubblico) e il spelling `Paccorabanne`.
  - Aggiunta pillola rapida `📸🍻 L'Annuncio dei «Cretini»!` nel banner FOMO in Home Page.

## [1.2.1] - 2026-10-15
### Added 🚀
- 🚗 **Milano Express sulla Mappa (`/map`, `src/data/cars.json`, `src/data/macchine.csv`)**: Aggiunta macchina confermata (🟢) da **Milano** con **Ludovico B.** (+1 papà in forse, + **Luca F.** anche lui confermato da Milano).
- 🔍 **Riconciliazione Automatica Mappa Auto (`reconcile_cars` in `scripts/crunch_csv.py`)**: Ora `just sync` / `just crunch` incrocia automaticamente i dati del Form RSVP con `src/data/cars.json` e avvisa se ci sono invitati fuori provincia (o confermati come Dario da Torino) non ancora allineati sulla mappa `/map`.

## [1.2.0] - 2026-10-14
### Added 🚀
- 🥂 **Pagina FOMO «Chi c'è? Confermati & In Forse» (`/invitati`)**:
  - Nuova pagina interattiva divisa in 3 sezioni: **🟢 Confermati Ufficiali (da Form)**, **🟡 In Forse (da Form)** e **💬 Promessi su WhatsApp / Carovane (manca il Form!)** con monito goliardico di Ermete Bottazzi.
  - 🔒 **Privacy-First (`Nome C.` + `+1`)**: cognomi abbreviati automaticamente (`Riccardo C.`, `Barbara N.`, `Guido M.`) e nomi di morose/partner/figli nascosti dietro pillole `+1` / `+Famiglia`.
  - 🎭 **Soprannomi Goliardici (`src/data/nicknames.csv`)**: supporto per nickname ufficiali (`Palladius`, `Giua'`, `Fraffo`, `Burattino`, `Aladano`, `Naser`, `Levriero`, `Pacco Raban`, `Cipolla`, `Lord O`, `Sonanimalo`) con promozione automatica degli amici storici inseriti nel campo `+1` (es. `Stefano G. -> «Giua'»`).
  - 🔍 **Filtri & Ricerca Istantanea**: barra progresso FOMO, filtri per stato/nickname/+1 e ricerca live per nome, soprannome o città.
  - 🔗 Link aggiunto in Navbar, Mobile Drawer, Footer, Hero CTA, FOMO Banner in Home e pagina `/stats`.

## [1.1.0] - 2026-10-14
### Added 🚀
- 🤌 **Whitelist/Blacklist Invitati** (`scripts/invitati.py`): gestione di chi scrive fuori form ("io ci sono" / "io non ci sono") così si smette di chiederglielo. Fonte di verità: tab `CAFONAZZI` del Google Sheet RSVP (live), esteso con `Soprannome`, `Gruppo`, `Stato` (dropdown ✅/❌/⏳/🤐) e `Fonte`. Comandi `setup` (migra le righe legacy), `add` (upsert, no duplicati), `list`, `dump`.
- 📦 **`just dump`**: ora fa `sync` + `invitati-dump` → `src/data/invitati.csv` (pubblico, sanitizzato: niente cognomi/note) e `private/invitati_full.csv` (gitignored).
- 🍻 **`just invitati-seed-goliardia`**: seed idempotente dei 6 della *Goliardia Bologna* (Aladano, Naser, Fraffo/Maurizio Guerra, Levriero, Pacco Raban, Cipolla) come ⏳ FORSE.
- 🧪 14 test offline (`scripts/test_invitati.py`) su migrazione, upsert e sanitizzazione.

### Changed 🔄
- 🛠️ `Justfile`: prima recipe è `list` (così `just` mostra l'help), export `UV_INDEX_URL` per Derek.

## [1.0.14] - 2026-09-21
### Changed 🔄
- ✉️ **Pagina Contatti**: Rimossa la form email rotta. Ora la pagina mostra solo: 📢 WhatsApp (⭐ consigliato), ✈️ Telegram (backup), e ✍️ Form RSVP con avviso ⚠️ "il posto a tavola NON è garantito senza registrazione".

## [1.0.13] - 2026-09-15
### Changed 🔄
- 🛏️ **Letti Confermati vs In Forse**: Split dei posti letto in `confirmed_beds` (🟢) e `maybe_beds` (🟡) in base allo stato di partecipazione. La pagina `/stats` ora mostra il breakdown dettagliato. Il campo `need_accomodation` rimane come somma totale per backward compatibility.

## [1.0.12] - 2026-09-09
### Changed 🔄
- 🚗 **Mappa & Passaggi (`/map`)**: Sostituito il vecchio bottone contatti con i bottoni diretti della community *"Chiedi su WhatsApp"* e *"Chiedi su Telegram"* nel box di condivisione del viaggio.

## [1.0.11] - 2026-09-08
### Added 🚀
- 🎶 **Musica & Playlist**: Added YouTube playlist link for "Ric al Piano" with hover tooltip to homepage hero subtitle and evening program timeline.
- 🚴 **Triathlon & Strava**: Linked triathlon in hero subtitle to Riccardo's official Strava athlete profile (`athletes/4774708`).
- 🍕 **Scelte Gastronomiche**: Linked avant-garde culinary experiments directly to "I renounce my Italian citizenship" video and cleaned up redundant callout card.
- ⏰ **Programma Compatto**: Ridisegnata la timeline della serata in un formato bullet point compatto ed essenziale a partire dalle 18:00 (HH:MM con descrizione snella in mezza pagina).

## [1.0.10] - 2026-09-05
### Changed 🔄
- 🇨🇭 **Coordinate Svizzera su Lugano**: Spostato il punto di riferimento svizzero su Lugano (`[46.0037, 8.9511]`) permettendo alla mappa di aumentare di 1 livello lo zoom mantenendo visibili tutti i punti da Torino, Abruzzo e Svizzera.
- 🔗 **Promozione Mappa in Home Page**:
  - Aggiunto bottone dorato prominente *"Mappa Auto & Carovane 🚗🗺️"* tra le CTA dell'Hero header.
  - Aggiunta pillola interattiva con link alla mappa nel banner FOMO sopra il modulo RSVP.

## [1.0.9] - 2026-09-05
### Changed 🔄
- 🍷 **Venue Pin "Ai Dossi" ad alta visibilità**: Ridelineato e ingrandito il marker della venue sulla mappa (da 36px a 52px, glow radiale aumentato da 44px a 72px) con icona bicchiere di vino 🍷, badge dorato "50" e pill identificativo chiaro "🏰 Ai Dossi (Conselice)".

## [1.0.8] - 2026-09-05
### Added 🚀
- 🗺️ **Pipeline Approssimazione Città & Coordinate**: Introdotto `src/data/city_mappings.csv` e documentazione `docs/LOCATION_APPROXIMATION.md` per normalizzare gli input liberi a livello di provincia (Italia) e nazione (estero) con relative coordinate.
- 🧪 **Test Suite per Crunching**: Aggiornati i test in `scripts/test_crunch_csv.py` per validare l'approssimazione delle coordinate geografiche e l'aggregazione dei partecipanti.
- 💬 **Canali Community**: Aggiunti link diretti al Canale Annunci WhatsApp e al Gruppo Community Telegram nella navbar, nel footer e nella pagina contatti.

### Changed 🔄
- 🚗 **Mappa delle Macchine (`/map`)**:
  - Semplificata la convenzione colori in binario: 🟢 **Verde (Sicuro / Confermato)** e 🟡 **Giallo (In Forse / In Definizione)**.
  - Aggiornato il cluster **Svizzera (Zurigo)** a 9 persone confermate (equipaggio Palladius + Pizzorni + Patrignani).
  - Creato il cluster **Rimini** aggregando Andrea Degli Angeli (San Marino) e Francesco Bullini ("Parigi -> Rimini -> Conselice").
- 📊 **FOMO Stats Sync**: Sincronizzati nuovi dati partecipanti via Google Sheets (15 risposte, 22 ospiti confermati, 13 posti letto).

## [1.0.7] - 2026-08-27
### Changed 🔄
- 🗺️ **Cartografia Google Maps**: Aggiornato il layer della mappa con le tessere e lo stile ufficiale di **Google Maps** (Roadmap) per una perfetta resa estetica Noogler-approved! 🗺️✨

## [1.0.6] - 2026-08-26
### Added 🚀
- 🇨🇭 **Equipaggio Svizzera (Zurigo)**: Aggiunta macchina da 4 persone in partenza da Zurigo via San Gottardo / Chiasso / A1.
- 🗺️ **Mappa e Tile Layer**: Integrato layer OpenStreetMap ufficiale (senza watermark/API key) con inquadratura dinamica `fitBounds` estesa per abbracciare l'intero arco alpino fino a Zurigo e Ginevra.

## [1.0.5] - 2026-08-26
### Changed 🔄
- 🗺️ **Mappa Carpooling (`/map`)**: Semplificato il layout rimuovendo la sezione con l'elenco verboso delle schede dettagli, mantenendo la mappa interattiva a tutto schermo, indicatori KPI e CTA RSVP.

## [1.0.4] - 2026-08-26
### Added 🚀
- 🗺️ **Mappa Carpooling & Carovane (`/map`)**: Aggiunto nuovo endpoint interattivo con mappa Leaflet del Nord & Centro Italia focalizzata sulla venue *Ai Dossi* (Conselice).
- 🚗 **Marker Auto & Equipaggi**:
  - 🟢 **Bologna**: Auto confermata con tooltip "Naser e Karaoke 🎤🚗".
  - 🟡 **Torino**: Badge multiplo (`2 🚗`) per le 2 auto dell'equipaggio sabaudo.
  - 🟡 **Perugia**: 1 auto in organizzazione per la risalita via E45.
  - 👑 **Venue**: Pin dorato animato pulsante su Ai Dossi.
- 📦 **Dati Statici (`src/data/cars.json`)**: Struttura JSON estendibile per sincronizzazione futura con database/fogli.
- 🌐 Supporto multilingua completo (IT/EN) e schede interattive con zoom automatico sulla mappa.

## [1.0.3] - 2026-08-26
### Changed 🔄
- 📊 **FOMO Stats Sync**: Sincronizzati nuovi partecipanti da Google Sheets (12 risposte, 20 confermati, 10 posti letto).

## [1.0.2] - 2026-08-19
### Added 🚀
- 📊 **Dashboard & Stats**: Built a standalone `/stats` page rendering real-time capacity and RSVP form responses.
- 🐍 **Data Pipeline**: Added a Python script (`crunch_csv.py`) and a `just crunch` target to calculate and synchronize Google Forms CSV exports into the UI.
- 🔒 **Security**: Hardened credentials and secrets by utilizing `.env` and `private/` folder instead of hardcoded strings.

## [1.0.1] - 2026-08-19
### Added 🚀
- ✨ Embedded Google Form directly into `index.astro` so users can RSVP without leaving the site.
- 📊 Added a FOMO statistics banner above the RSVP form showing confirmed guests and remaining beds.
- ✉️ Added a contact prompt section linking to `/contatti` for users with questions.
