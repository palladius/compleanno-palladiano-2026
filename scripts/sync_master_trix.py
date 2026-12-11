# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "gspread",
#     "python-dotenv"
# ]
# ///

"""
Genera e sincronizza il TRIX RAGIONATO (Riccardo & AI):
- 1 riga = 1 Gruppo Familiare / Nucleo (es. 'Ridge +2' = Riccardo Bellosi, Alice e Michelino; 'Giua +1' = Stefano e Barbara)
- Granularità Geografica Progressiva ("Lente d'Ingrandimento"):
    * Lontano -> Nazione (Svizzera, Austria, UK/Irlanda)
    * Media distanza -> Città/Regione (Torino, Milano, Marche, Perugia, Roma, Abruzzo)
    * Emilia-Romagna -> Città (Rimini/RSM, Modena, Bologna, Castel Guelfo)
    * Intra-Moenia / Vicinissimi -> Comune specifico (Ferrara, Pieve di Cento, Argenta!)
"""

import csv
import os
import gspread
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MASTER_SHEET_ID = "1bJ5Ae1zAyR9NfkM9BUQIo6JBO8Pp0uxKGX0tiZlangM"
SHEET_ID = os.getenv("PRIVATE_MASTER_SHEET_ID", DEFAULT_MASTER_SHEET_ID)
CREDENTIALS_FILE = "private/fomo-reader.json"
LOCAL_RAGIONATO_CSV = "private/trix_ragionato.csv"
LOCAL_MASTER_CSV = "private/master_invitati.csv"
LOCAL_CARS_CSV = "src/data/macchine.csv"

HEADERS = [
    "Fascia Distanza",
    "Zona (Lente Geografica)",
    "Gruppo Familiare (Etichetta)",
    "Componenti del Gruppo",
    "Stato",
    "Confermati",
    "In Forse",
    "Letti Ai Dossi",
    "Cena 28 (EN-Only)",
    "Gita 30 (Ravenna)",
    "Auto / Trasporto",
    "Diete / Note & Dediche",
    "Fonte"
]

# Tabella ragionata per nuclei familiari e zoom geografico progressivo
RAGIONATO_GROUPS = [
    # ==================== 1. ESTERO (PER NAZIONE) ====================
    {
        "Fascia Distanza": "1. Estero (Nazione)",
        "Zona (Lente Geografica)": "🇨🇭 Svizzera",
        "Gruppo Familiare (Etichetta)": "Palladius +3",
        "Componenti del Gruppo": "Riccardo Carlesso, Kate, Ale, Seby",
        "Stato": "🟢 Presenti",
        "Confermati": 4,
        "In Forse": 0,
        "Letti Ai Dossi": 4,
        "Cena 28 (EN-Only)": "Sì (Host)",
        "Gita 30 (Ravenna)": "Sì (Host)",
        "Auto / Trasporto": "Auto 1 - Swiss Express (4/5)",
        "Diete / Note & Dediche": "Kate vegetariana • Pinguini Tattici Nucleari",
        "Fonte": "Form #7"
    },
    {
        "Fascia Distanza": "1. Estero (Nazione)",
        "Zona (Lente Geografica)": "🇨🇭 Svizzera",
        "Gruppo Familiare (Etichetta)": "Pizzorni +3",
        "Componenti del Gruppo": "Paolo Pizzorni, Diana Lupandina, Sofia (10), Patricia (8)",
        "Stato": "🟢 Presenti",
        "Confermati": 4,
        "In Forse": 0,
        "Letti Ai Dossi": 4,
        "Cena 28 (EN-Only)": "Da sentire",
        "Gita 30 (Ravenna)": "Da sentire",
        "Auto / Trasporto": "Auto 2 - Solothurn Express (4/5)",
        "Diete / Note & Dediche": "Guns N' Roses, Queen, Aerosmith (Oberbuchsiten, CH)",
        "Fonte": "Form #6"
    },
    {
        "Fascia Distanza": "1. Estero (Nazione)",
        "Zona (Lente Geografica)": "🇨🇭 Svizzera",
        "Gruppo Familiare (Etichetta)": "Patrignani +1",
        "Componenti del Gruppo": "Andrea Patrignani, Viktoriya Shablina",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 0,
        "Letti Ai Dossi": 2,
        "Cena 28 (EN-Only)": "Da sentire",
        "Gita 30 (Ravenna)": "Da sentire",
        "Auto / Trasporto": "Auto 3 - Shuttle Patrignani (2/5)",
        "Diete / Note & Dediche": "Da Zurigo o da Fano",
        "Fonte": "Form #14"
    },
    {
        "Fascia Distanza": "1. Estero (Nazione)",
        "Zona (Lente Geografica)": "🇦🇹 Austria",
        "Gruppo Familiare (Etichetta)": "Vicky +1",
        "Componenti del Gruppo": "Victoria Anreiter, Simon Anreiter",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 0,
        "Letti Ai Dossi": 1,
        "Cena 28 (EN-Only)": "Sì! (Ospite d'onore EN)",
        "Gita 30 (Ravenna)": "Probabile",
        "Auto / Trasporto": "Auto 9 - Danubio Express (2/5)",
        "Diete / Note & Dediche": "Da Vienna (AT) • 1 camera matrimoniale",
        "Fonte": "Form #22"
    },
    {
        "Fascia Distanza": "1. Estero (Nazione)",
        "Zona (Lente Geografica)": "🇬🇧 UK / 🇮🇪 Irlanda",
        "Gruppo Familiare (Etichetta)": "Chiara Tixi",
        "Componenti del Gruppo": "Chiara Tixi",
        "Stato": "🔴 Assente",
        "Confermati": 0,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "No",
        "Gita 30 (Ravenna)": "No",
        "Auto / Trasporto": "—",
        "Diete / Note & Dediche": "Prenotato volo Londra il 28",
        "Fonte": "Cafonazzi"
    },
    {
        "Fascia Distanza": "1. Estero (Nazione)",
        "Zona (Lente Geografica)": "🇬🇧 UK / 🇮🇪 Irlanda",
        "Gruppo Familiare (Etichetta)": "Matteo Atti",
        "Componenti del Gruppo": "Matteo Atti",
        "Stato": "🔴 Assente",
        "Confermati": 0,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "No",
        "Gita 30 (Ravenna)": "No",
        "Auto / Trasporto": "—",
        "Diete / Note & Dediche": "Londra/Argenta • In montagna col papà",
        "Fonte": "Cafonazzi"
    },
    {
        "Fascia Distanza": "1. Estero (Nazione)",
        "Zona (Lente Geografica)": "🇬🇧 UK / 🇮🇪 Irlanda",
        "Gruppo Familiare (Etichetta)": "Cormac Ó Cianáin (Dublino)",
        "Componenti del Gruppo": "Cormac Ó Cianáin (cocianain@gmail.com)",
        "Stato": "🔴 Assente",
        "Confermati": 0,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "No",
        "Gita 30 (Ravenna)": "No",
        "Auto / Trasporto": "—",
        "Diete / Note & Dediche": "Can't make it, see you in Dublin :)",
        "Fonte": "Form #20"
    },

    # ==================== 2. ITALIA LUNGA/MEDIA DISTANZA ====================
    {
        "Fascia Distanza": "2. Italia Nord/Centro/Sud",
        "Zona (Lente Geografica)": "Torino",
        "Gruppo Familiare (Etichetta)": "Dario +1",
        "Componenti del Gruppo": "Dario Verrecchia, Behidzhe Nezhdet Mustafa",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 0,
        "Letti Ai Dossi": 2,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 7 - Torino Ricky Le Roy (2/2)",
        "Diete / Note & Dediche": "Moglie no maiale • Palladius DJ come Ricky Le Roy",
        "Fonte": "Form #16"
    },
    {
        "Fascia Distanza": "2. Italia Nord/Centro/Sud",
        "Zona (Lente Geografica)": "Torino",
        "Gruppo Familiare (Etichetta)": "Lord O (+2?)",
        "Componenti del Gruppo": "Lord O (equipaggio sabaudo)",
        "Stato": "🟡 In Forse (Non in Form)",
        "Confermati": 0,
        "In Forse": 3,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 8 - Torino Express (in forse)",
        "Diete / Note & Dediche": "Ancora da registrare sul Form RSVP",
        "Fonte": "Macchine"
    },
    {
        "Fascia Distanza": "2. Italia Nord/Centro/Sud",
        "Zona (Lente Geografica)": "Milano",
        "Gruppo Familiare (Etichetta)": "Besana (+1?) & Fregoso",
        "Componenti del Gruppo": "Ludovico Besana (+ forse papà), Luca Fregoso",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 1,
        "Letti Ai Dossi": 2,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 6 - Meneghino Express (2-3/5)",
        "Diete / Note & Dediche": "Fregoso: no pesce, molluschi, crostacei (2 moduli: #17 e #21)",
        "Fonte": "Form #17, #21"
    },
    {
        "Fascia Distanza": "2. Italia Nord/Centro/Sud",
        "Zona (Lente Geografica)": "Marche (Fabriano)",
        "Gruppo Familiare (Etichetta)": "El Fero",
        "Componenti del Gruppo": "Luca Ferroni",
        "Stato": "🟢 Presente",
        "Confermati": 1,
        "In Forse": 0,
        "Letti Ai Dossi": 1,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 10 - Marche Express (1/5, 4 liberi)",
        "Diete / Note & Dediche": "Invecchi e diventi saggio, ma sai rimanere stupido!!!",
        "Fonte": "Form #12"
    },
    {
        "Fascia Distanza": "2. Italia Nord/Centro/Sud",
        "Zona (Lente Geografica)": "Perugia",
        "Gruppo Familiare (Etichetta)": "Sonanimalo (+2?)",
        "Componenti del Gruppo": "Sonanimalo (equipaggio umbro)",
        "Stato": "🟡 In Forse (Non in Form)",
        "Confermati": 0,
        "In Forse": 3,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 11 - Grifone Express (E45)",
        "Diete / Note & Dediche": "Ancora da registrare sul Form RSVP",
        "Fonte": "Macchine"
    },
    {
        "Fascia Distanza": "2. Italia Nord/Centro/Sud",
        "Zona (Lente Geografica)": "Roma",
        "Gruppo Familiare (Etichetta)": "Silvia Cadonici",
        "Componenti del Gruppo": "Silvia Cadonici",
        "Stato": "🟡 In Forse",
        "Confermati": 0,
        "In Forse": 1,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Treno / Aggancio E45",
        "Diete / Note & Dediche": "Have a very yellow birthday",
        "Fonte": "Form #23"
    },
    {
        "Fascia Distanza": "2. Italia Nord/Centro/Sud",
        "Zona (Lente Geografica)": "Abruzzo (Raiano)",
        "Gruppo Familiare (Etichetta)": "Burattino (Fabio Mattei)",
        "Componenti del Gruppo": "Fabio Mattei",
        "Stato": "🟡 In Forse",
        "Confermati": 0,
        "In Forse": 1,
        "Letti Ai Dossi": 1,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Treno da Raiano -> Auto 12 a Rimini",
        "Diete / Note & Dediche": "500 miles",
        "Fonte": "Form #5"
    },

    # ==================== 3. EMILIA-ROMAGNA (PER CITTÀ) ====================
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Rimini / San Marino",
        "Gruppo Familiare (Etichetta)": "Francesco Bullini",
        "Componenti del Gruppo": "Francesco Bullini (Parigi -> Rimini)",
        "Stato": "🟡 In Forse",
        "Confermati": 0,
        "In Forse": 1,
        "Letti Ai Dossi": 1,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 12 - Riviera Express (con Mattei)",
        "Diete / Note & Dediche": "Chiede 1 letto ad Ai Dossi",
        "Fonte": "Form #15"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Rimini / San Marino",
        "Gruppo Familiare (Etichetta)": "Andrea Degli Angeli",
        "Componenti del Gruppo": "Andrea Degli Angeli (San Marino RSM)",
        "Stato": "🔴 Assente",
        "Confermati": 0,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "No",
        "Gita 30 (Ravenna)": "No",
        "Auto / Trasporto": "—",
        "Diete / Note & Dediche": "Aggiornato 28/10: Purtroppo non riesco a venire 😢",
        "Fonte": "Form #13"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Modena",
        "Gruppo Familiare (Etichetta)": "Emiliano Della Casa",
        "Componenti del Gruppo": "Emiliano Della Casa",
        "Stato": "🟢 Presente",
        "Confermati": 1,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 5 - Via Emilia",
        "Diete / Note & Dediche": "Intollerante a Javascript",
        "Fonte": "Form #18"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Modena",
        "Gruppo Familiare (Etichetta)": "Maurizio Ipsale",
        "Componenti del Gruppo": "Maurizio Ipsale",
        "Stato": "🔴 Assente",
        "Confermati": 0,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "—",
        "Diete / Note & Dediche": "Non ce la fa",
        "Fonte": "Cafonazzi"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Bologna",
        "Gruppo Familiare (Etichetta)": "Campana +1",
        "Componenti del Gruppo": "Francesco Campana, Ingrid Curtarello",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "🤷🏻 NON Saprei...",
        "Auto / Trasporto": "Auto 5 - Bologna Express #2",
        "Diete / Note & Dediche": "Bohemian Rhapsody suonata da Riccardo!",
        "Fonte": "Form #24"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Bologna",
        "Gruppo Familiare (Etichetta)": "Pentimalli +1",
        "Componenti del Gruppo": "Carlo Pentimalli, Rossella Fava",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 5 - Bologna Express #2",
        "Diete / Note & Dediche": "Non cose troppo sane • Fairytale of New York (Pogues)",
        "Fonte": "Form #25"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Bologna",
        "Gruppo Familiare (Etichetta)": "Tacchini (+ Naser)",
        "Componenti del Gruppo": "Alessandro Tacchini (+ Naser alla guida)",
        "Stato": "🟢 Presente",
        "Confermati": 1,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 4 - Carovana Karaoke #1",
        "Diete / Note & Dediche": "Richiesta musicale: Gigi DJ playlist",
        "Fonte": "Form #9"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Bologna",
        "Gruppo Familiare (Etichetta)": "Massimiliano Guarino",
        "Componenti del Gruppo": "Massimiliano Guarino",
        "Stato": "🟢 Presente",
        "Confermati": 1,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "🤷🏻 NON Saprei...",
        "Auto / Trasporto": "Auto 5 - Bologna Express #2 (con l'amico Pentimalli)",
        "Diete / Note & Dediche": "NO posto letto: se è senza macchina può scendere e risalire con l'amico Pentimalli • In every street (Dire Straits)",
        "Fonte": "Form #26"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Bologna",
        "Gruppo Familiare (Etichetta)": "Guernelli & Guerra",
        "Componenti del Gruppo": "Federico Guernelli, Maurizio Guerra",
        "Stato": "🟡 In Forse",
        "Confermati": 0,
        "In Forse": 2,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 4 / Auto 5 Bologna",
        "Diete / Note & Dediche": "2 moduli in forse da Bologna (#10 e #19)",
        "Fonte": "Form #10, #19"
    },
    {
        "Fascia Distanza": "3. Emilia-Romagna",
        "Zona (Lente Geografica)": "Castel Guelfo (BO)",
        "Gruppo Familiare (Etichetta)": "Marchigiani +1",
        "Componenti del Gruppo": "Guido Marchigiani, Madelyn Robles",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Auto 4 - Carovana Karaoke #1",
        "Diete / Note & Dediche": "No carne maiale • Il barone fanfulla",
        "Fonte": "Form #11"
    },

    # ==================== 4. INTRA-MOENIA / VICINISSIMI (COMUNE PER COMUNE!) ====================
    {
        "Fascia Distanza": "4. Intra-Moenia (Micro-Lente)",
        "Zona (Lente Geografica)": "Pieve di Cento (FE)",
        "Gruppo Familiare (Etichetta)": "Andrea Mosca",
        "Componenti del Gruppo": "Andrea Mosca",
        "Stato": "🟠 Da Invitare (90%)",
        "Confermati": 0,
        "In Forse": 1,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Autonomo",
        "Diete / Note & Dediche": "Da invitare più in là (prob. 90%)",
        "Fonte": "Cafonazzi"
    },
    {
        "Fascia Distanza": "4. Intra-Moenia (Micro-Lente)",
        "Zona (Lente Geografica)": "Ferrara / Zona",
        "Gruppo Familiare (Etichetta)": "Verlato +2",
        "Componenti del Gruppo": "Alessandro Verlato, Valentina, Vittoria",
        "Stato": "🟢 Presenti",
        "Confermati": 3,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Autonomo (Intra-moenia)",
        "Diete / Note & Dediche": "Famiglia al completo",
        "Fonte": "Form #2"
    },
    {
        "Fascia Distanza": "4. Intra-Moenia (Micro-Lente)",
        "Zona (Lente Geografica)": "Argenta (FE)",
        "Gruppo Familiare (Etichetta)": "Ridge +2 (Alice e Michelino)",
        "Componenti del Gruppo": "Riccardo Bellosi (Ridge), Alice Nazzadri, Michele Tedeschi (Michelino)",
        "Stato": "🟢 Presenti",
        "Confermati": 3,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Autonomo (Argenta)",
        "Diete / Note & Dediche": "Michelino: no tonno e zucchine :D (Uniti Form #1 + Form #4)",
        "Fonte": "Form #1 + #4"
    },
    {
        "Fascia Distanza": "4. Intra-Moenia (Micro-Lente)",
        "Zona (Lente Geografica)": "Argenta (FE)",
        "Gruppo Familiare (Etichetta)": "Giua +1 (Stefano e Barbara)",
        "Componenti del Gruppo": "Stefano Giovannini (Giua), Barbara Neri",
        "Stato": "🟢 Presenti",
        "Confermati": 2,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Autonomo (Argenta)",
        "Diete / Note & Dediche": "No formaggio",
        "Fonte": "Form #3"
    },
    {
        "Fascia Distanza": "4. Intra-Moenia (Micro-Lente)",
        "Zona (Lente Geografica)": "Argenta (FE)",
        "Gruppo Familiare (Etichetta)": "Antonella Travasoni",
        "Componenti del Gruppo": "Antonella Travasoni",
        "Stato": "🟢 Presente",
        "Confermati": 1,
        "In Forse": 0,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Autonomo (Arzenta)",
        "Diete / Note & Dediche": "Celiaca! • Disco Inferno!",
        "Fonte": "Form #8"
    },
    {
        "Fascia Distanza": "4. Intra-Moenia (Micro-Lente)",
        "Zona (Lente Geografica)": "Argenta (FE)",
        "Gruppo Familiare (Etichetta)": "Davide Scheda",
        "Componenti del Gruppo": "Davide Scheda",
        "Stato": "🟠 Cafonazzo (50%)",
        "Confermati": 0,
        "In Forse": 1,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Autonomo (Argenta)",
        "Diete / Note & Dediche": "Non ha ancora compilato il form (prob. 50%)",
        "Fonte": "Cafonazzi"
    },
    {
        "Fascia Distanza": "4. Intra-Moenia (Micro-Lente)",
        "Zona (Lente Geografica)": "Argenta (FE)",
        "Gruppo Familiare (Etichetta)": "Bocia (Riccardo Rossi)",
        "Componenti del Gruppo": "Riccardo Rossi (aka Bocia)",
        "Stato": "🟠 Passa a bere (Cena 20%)",
        "Confermati": 0,
        "In Forse": 1,
        "Letti Ai Dossi": 0,
        "Cena 28 (EN-Only)": "",
        "Gita 30 (Ravenna)": "",
        "Auto / Trasporto": "Autonomo (Argenta)",
        "Diete / Note & Dediche": "Fa passaggio per bere qualcosa • Per cena dato al 20%",
        "Fonte": "Cafonazzi"
    },
]

LOCAL_RAGIONATO_MD = "private/TRIX_RAGIONATO.md"


def write_markdown_summary(groups, tot_conf, tot_maybe, tot_beds):
    lines = [
        "# 🪄 Trix Ragionato — Lo Spreadsheet Magico del 50° Palladiano",
        "",
        f"- **🟢 Sicuri (Confermati)**: **{tot_conf} persone**",
        f"- **🟡/🟠 In Forse (Form + Cafonazzi/Macchine)**: **{tot_maybe} persone**",
        f"- **🔴 Sicuramente No (Assenti)**: **5 gruppi/persone** (Chiara Tixi, Matteo Atti, Cormac Ó Cianáin, Andrea Degli Angeli, Maurizio Ipsale)",
        f"- **🛏️ Posti Letto Richiesti ad Ai Dossi**: **{tot_beds} / 35** ({35 - tot_beds} rimanenti)",
        "",
        "| Zona (Lente Geografica) | Gruppo / Nucleo | Componenti | Stato | 🟢 Sicuri | 🟡 Forse | 🛏️ Letti | 🇬🇧 Cena 28 | 🏛️ Gita 30 | 🚗 Auto / Trasporto | Note & Dediche | Fonte |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |",
    ]
    for g in groups:
        lines.append(
            f"| {g['Zona (Lente Geografica)']} | **{g['Gruppo Familiare (Etichetta)']}** | {g['Componenti del Gruppo']} | {g['Stato']} | {g['Confermati']} | {g['In Forse']} | {g['Letti Ai Dossi']} | {g['Cena 28 (EN-Only)'] or '—'} | {g['Gita 30 (Ravenna)'] or '—'} | {g['Auto / Trasporto']} | {g['Diete / Note & Dediche']} | `{g['Fonte']}` |"
        )
    with open(LOCAL_RAGIONATO_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def format_trix_sheet(sh, ws_ragionato, groups):
    sheet_id = ws_ragionato.id
    requests = [
        # Header style: Dark Navy/Charcoal background, Gold/White bold text
        {
            "repeatCell": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": 0,
                    "endRowIndex": 1,
                    "startColumnIndex": 0,
                    "endColumnIndex": len(HEADERS),
                },
                "cell": {
                    "userEnteredFormat": {
                        "backgroundColor": {"red": 0.12, "green": 0.16, "blue": 0.23},
                        "textFormat": {
                            "foregroundColor": {"red": 1.0, "green": 0.84, "blue": 0.0},
                            "bold": True,
                            "fontSize": 10,
                        },
                        "horizontalAlignment": "CENTER",
                    }
                },
                "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)",
            }
        }
    ]

    for idx, g in enumerate(groups, start=1):
        stato = g.get("Stato", "")
        if "🟢" in stato:
            bg = {"red": 0.90, "green": 0.96, "blue": 0.92}  # soft green
        elif "🟡" in stato:
            bg = {"red": 1.0, "green": 0.97, "blue": 0.88}   # soft yellow
        elif "🟠" in stato:
            bg = {"red": 1.0, "green": 0.93, "blue": 0.87}   # soft orange
        elif "🔴" in stato:
            bg = {"red": 0.98, "green": 0.89, "blue": 0.89}  # soft red
        else:
            bg = {"red": 1.0, "green": 1.0, "blue": 1.0}

        requests.append(
            {
                "repeatCell": {
                    "range": {
                        "sheetId": sheet_id,
                        "startRowIndex": idx,
                        "endRowIndex": idx + 1,
                        "startColumnIndex": 0,
                        "endColumnIndex": len(HEADERS),
                    },
                    "cell": {"userEnteredFormat": {"backgroundColor": bg}},
                    "fields": "userEnteredFormat.backgroundColor",
                }
            }
        )

    # Totals row formatting
    total_row_idx = len(groups) + 1
    requests.append(
        {
            "repeatCell": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": total_row_idx,
                    "endRowIndex": total_row_idx + 1,
                    "startColumnIndex": 0,
                    "endColumnIndex": len(HEADERS),
                },
                "cell": {
                    "userEnteredFormat": {
                        "backgroundColor": {"red": 0.95, "green": 0.91, "blue": 0.78},
                        "textFormat": {"bold": True, "fontSize": 11},
                    }
                },
                "fields": "userEnteredFormat(backgroundColor,textFormat)",
            }
        }
    )

    # Auto-resize columns
    requests.append(
        {
            "autoResizeDimensions": {
                "dimensions": {
                    "sheetId": sheet_id,
                    "dimension": "COLUMNS",
                    "startIndex": 0,
                    "endIndex": len(HEADERS),
                }
            }
        }
    )

    sh.batch_update({"requests": requests})


def sync_csv_to_worksheet(sh, title, csv_path):
    if not os.path.exists(csv_path):
        return
    with open(csv_path, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        return
    try:
        ws = sh.worksheet(title)
    except Exception:
        ws = sh.add_worksheet(title=title, rows=max(100, len(rows) + 10), cols=len(rows[0]))
    ws.clear()
    ws.update(rows, "A1", value_input_option="USER_ENTERED")
    sh.batch_update(
        {
            "requests": [
                {
                    "repeatCell": {
                        "range": {
                            "sheetId": ws.id,
                            "startRowIndex": 0,
                            "endRowIndex": 1,
                            "startColumnIndex": 0,
                            "endColumnIndex": len(rows[0]),
                        },
                        "cell": {
                            "userEnteredFormat": {
                                "backgroundColor": {"red": 0.12, "green": 0.16, "blue": 0.23},
                                "textFormat": {
                                    "foregroundColor": {"red": 1.0, "green": 0.84, "blue": 0.0},
                                    "bold": True,
                                },
                            }
                        },
                        "fields": "userEnteredFormat(backgroundColor,textFormat)",
                    }
                },
                {
                    "autoResizeDimensions": {
                        "dimensions": {
                            "sheetId": ws.id,
                            "dimension": "COLUMNS",
                            "startIndex": 0,
                            "endIndex": len(rows[0]),
                        }
                    }
                },
            ]
        }
    )


def main():
    os.makedirs(os.path.dirname(LOCAL_RAGIONATO_CSV), exist_ok=True)
    with open(LOCAL_RAGIONATO_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(RAGIONATO_GROUPS)

    tot_conf = sum(g["Confermati"] for g in RAGIONATO_GROUPS)
    tot_maybe = sum(g["In Forse"] for g in RAGIONATO_GROUPS)
    tot_beds = sum(g["Letti Ai Dossi"] for g in RAGIONATO_GROUPS)
    write_markdown_summary(RAGIONATO_GROUPS, tot_conf, tot_maybe, tot_beds)

    print(f"✅ Salvato Trix Ragionato per Gruppi Familiari in: {LOCAL_RAGIONATO_CSV} e {LOCAL_RAGIONATO_MD}")
    print(f"   📊 Totale Nuclei/Gruppi: {len(RAGIONATO_GROUPS)} | 🟢 Confermati: {tot_conf} | 🟡/🟠 In Forse/Cafonazzi: {tot_maybe} | 🛏️ Letti: {tot_beds}/35\n")

    gc = gspread.service_account(filename=CREDENTIALS_FILE)
    sh = gc.open_by_key(SHEET_ID)
    try:
        ws = sh.worksheet("TRIX_RAGIONATO")
    except Exception:
        ws = sh.add_worksheet(title="TRIX_RAGIONATO", rows=100, cols=len(HEADERS))

    last_data_row = len(RAGIONATO_GROUPS) + 1
    totals_row = [
        "TOTALE GENERALE",
        f"{len(RAGIONATO_GROUPS)} Gruppi / Nuclei",
        "",
        "Somma automatica (Sicuri / Forse / Letti):",
        "📊 TOTALE",
        f"=SUM(F2:F{last_data_row})",
        f"=SUM(G2:G{last_data_row})",
        f"=SUM(H2:H{last_data_row})",
        "",
        "",
        "",
        f"Capienza Letti Ai Dossi: {tot_beds}/35 ({35 - tot_beds} liberi)",
        "",
    ]

    values = [HEADERS] + [[g.get(h, "") for h in HEADERS] for g in RAGIONATO_GROUPS] + [totals_row]
    ws.clear()
    ws.update(values, "A1", value_input_option="USER_ENTERED")
    format_trix_sheet(sh, ws, RAGIONATO_GROUPS)

    sync_csv_to_worksheet(sh, "MASTER_INVITATI", LOCAL_MASTER_CSV)
    sync_csv_to_worksheet(sh, "MACCHINE", LOCAL_CARS_CSV)

    print(f"🎉 Trix Fisico Google Sheet aggiornato e formattato (3 tab: TRIX_RAGIONATO, MASTER_INVITATI, MACCHINE)!")
    print(f"🔗 Link diretto: https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit")


if __name__ == "__main__":
    main()
