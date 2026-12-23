export interface KaraokeLine {
  time: number;
  text: string;
  section?: string;
  isShout?: boolean;
  isInstrumental?: boolean;
}

export const KARAOKE_SONG = {
  titleIt: 'Da Bologna a Zurigo (Montecristo & Fittone)',
  titleEn: 'From Bologna to Zurich (Montecristo & Fittone)',
  subtitleIt: "L'Inno Ufficiale del 50° Compleanno Palladiano — Irish-Italian Folk-Rock (Lyria 4)",
  subtitleEn: 'Official 50th Palladian Birthday Anthem — Irish-Italian Folk-Rock (Lyria 4)',
  bpm: 126,
  durationSecs: 145.13,
  audioPath: '/audio/inno_50_palladiano.mp3',
  lrcPath: '/audio/inno_50_palladiano.lrc',
  srtPath: '/audio/inno_50_palladiano.srt',
  txtPath: '/audio/inno_50_palladiano.txt',
};

export const KARAOKE_LINES: KaraokeLine[] = [
  { time: 0.0, text: '🎻 [Intro: Tin Whistle, Fiddle & Fisarmonica...]', section: 'Intro', isInstrumental: true },
  { time: 7.85, text: 'Da Marchese a Questore di Montecristo, leggenda vera,', section: 'Strofa 1 — Goliardia & Viaggi' },
  { time: 12.0, text: 'poi Camerlengo del Fittone fino a tarda sera!' },
  { time: 15.48, text: 'Da Bologna a Torino e Perugia, brindando con gli amici,' },
  { time: 19.6, text: 'tra Ferrara, Padova e Trieste, mille notti felici!' },
  { time: 23.4, text: 'Poi valigia e asciugamano, quanti viaggi senza freno,' },
  { time: 27.25, text: 'da Dublino fino al lago di Zurigo, cielo sereno!' },
  { time: 31.05, text: 'Il senso della vita? È quarantadue!', section: 'Pre-Chorus — 42', isShout: true },
  { time: 34.95, text: 'Ma il vero incanto son le scelte tue!' },
  { time: 38.95, text: "Tanti auguri a te, Riccardo, re dell'allegria!", section: 'Ritornello' },
  { time: 42.5, text: "Alza il calice d'Amarone in festosa compagnia!" },
  { time: 46.04, text: 'Da Bologna fino a Zurigo, quanti viaggi e fantasia,' },
  { time: 50.15, text: 'grida forte "Snootchie Boochies!" — questa vita è una magia!', isShout: true },
  { time: 53.8, text: 'Oh-oh-oh, brinda insieme a noi!' },
  { time: 57.8, text: 'Oh-oh-oh, vivi i sogni tuoi!' },
  { time: 61.5, text: 'Con sua moglie Kate ha vinto tutto, un amore grande e vero:', section: 'Strofa 2 — Famiglia' },
  { time: 65.25, text: '"Ho fatto jackpot, the unicorn!" — il suo tesoro più sincero!', isShout: true },
  { time: 69.05, text: 'E i suoi figli meravigliosi, Ale e Sebi, che splendore:' },
  { time: 72.7, text: 'parlan già tre lingue al volo, pieni di grinta e buon umore!' },
  { time: 76.45, text: 'Tra pianoforte, nuoto e cavallo corron liberi nel vento,' },
  { time: 80.5, text: "papà Riccardo li guarda fiero, è l'uomo più contento!" },
  { time: 84.65, text: "Tanti auguri a te, Riccardo, re dell'allegria!", section: 'Ritornello' },
  { time: 87.9, text: "Alza il calice d'Amarone in festosa compagnia!" },
  { time: 91.75, text: 'Da Bologna fino a Zurigo, quanti viaggi e fantasia,' },
  { time: 95.5, text: 'grida forte "Snootchie Boochies!" — questa vita è una magia!', isShout: true },
  { time: 99.45, text: 'Oh-oh-oh, brinda insieme a noi!' },
  { time: 103.4, text: 'Oh-oh-oh, vivi i sogni tuoi!' },
  { time: 107.25, text: '"Don\'t Panic!" dice la guida, spegni il Cloud per una sera!', section: 'Bridge — Brindisi' },
  { time: 109.9, text: 'Tra un film cult, una battuta e una risata vera,' },
  { time: 111.95, text: 'da Montecristo al Fittone, questo cuore non invecchia mai!' },
  { time: 114.35, text: 'Uno, due, tre... Snootchie Boochies, vai!', isShout: true },
  { time: 116.9, text: "Tanti auguri a te, Riccardo, re dell'allegria!", section: 'Ritornello Finale' },
  { time: 120.25, text: "Alza il calice d'Amarone in festosa compagnia!" },
  { time: 124.15, text: 'Da Bologna fino a Zurigo, quanti viaggi e fantasia,' },
  { time: 127.9, text: 'grida forte "Snootchie Boochies!" — questa vita è una magia!', isShout: true },
  { time: 131.8, text: 'Oh-oh-oh, brinda insieme a noi!' },
  { time: 135.8, text: 'Tanti auguri Riccardo, re dei sogni tuoi!' },
  { time: 139.6, text: '🍻 SNOOTCHIE BOOCHIES!! 🍷🎉', section: 'Finale', isShout: true },
];
