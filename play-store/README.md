# Screenshot per il Play Store

Screenshot dell'app generati su emulatore con dati di esempio (nessun dato reale), pronti da caricare
nella scheda Play Console.

```
icon/             icona dell'app 512×512 (icon-512.png)
screenshots/
├── en-US/            inglese
│   ├── phone/        1080×2160  (9:18)
│   ├── tablet-7/     1200×1920  (7")
│   └── tablet-10/    1600×2560  (10")
└── it-IT/            italiano, stessa struttura
```

Ogni cartella contiene 7 immagini (8 per il telefono), in ordine di presentazione consigliato:

| File | Schermata |
|------|-----------|
| `01-home.png` | Giornata in corso con pausa e uscita stimata |
| `02-history.png` | Storico delle giornate |
| `03-edit-day.png` | Modifica di una giornata (due pause) |
| `04-statistics.png` | Statistiche e grafico degli ultimi 14 giorni |
| `05-settings.png` | Ore giornaliere, giorni lavorativi, notifica, backup |
| `06-statistics-dark.png` | Statistiche in tema scuro |
| `07-home-dark.png` | Home in tema scuro |
| `08-notification.png` | Notifica persistente della giornata (solo telefono) |

Play Console accetta fino a 8 screenshot per tipo di dispositivo; per i tablet sono opzionali.

## Come sono stati generati

Con lo script `tools/capture.py`, su emulatore con l'app debug installata:

```
python3 play-store/tools/capture.py --serial emulator-5554 --device phone
python3 play-store/tools/capture.py --serial emulator-5556 --device tablet-7
python3 play-store/tools/capture.py --serial emulator-5558 --device tablet-10   # in verticale
```

- Emulatori Pixel 9a (telefono, display forzato a 1080×2160 e 360 dpi), Tablet7_Store e Pixel_Tablet_Store
  (quest'ultimo ruotato in verticale: `settings put system user_rotation 1`)
- Orologio dell'emulatore spostato sul fuso Pacific/Kiritimati (UTC+14), così la "giornata in corso" cade
  nel pomeriggio qualunque sia l'ora reale
- Barra di stato pulita con la demo mode di Android (batteria piena, nessuna notifica)
- Dati demo generati dallo script e scritti direttamente nel DataStore dell'app: 20 giornate lavorative
  negli ultimi 27 giorni, un sabato lavorato e una giornata in corso. Nessun dato personale.
- `08-notification.png`: la card della notifica ritagliata dalla tendina (la tendina è nella lingua di
  sistema dell'emulatore, che senza root non si cambia) e appoggiata sulla Home sfocata. Serve Pillow
  (`pip install pillow`).
- Lingua dell'app cambiata con `adb shell cmd locale set-app-locales`; le schermate si ripetono
  identiche in ogni lingua
- Contenuto limitato a 640dp di larghezza sui tablet (vedi `WorkItOutAppEntry.kt`)

Per aggiungere una lingua basta tradurre `strings.xml`, aggiungere le etichette in `LABELS` dello script
e ripetere la cattura.

## Icona

`icon/icon-512.png` (512×512, PNG a 32 bit) è generata da `design/ic_launcher_playstore.svg` con
`python3 design/build_icon.py`, che aggiorna anche l'icona dell'app. Il Play Console applica da solo gli
angoli arrotondati: l'immagine è quadrata e piena.

## Immagine di copertina

`feature-graphic/it-IT/` e `feature-graphic/en-US/` contengono `feature-graphic.png` (1024×500, PNG a 24 bit,
senza trasparenza: il Play Console rifiuta il canale alpha). I sorgenti sono `design/feature_graphic_it.svg` e
`design/feature_graphic_en.svg` (testo convertito in tracciati se c'è Inkscape, quindi non serve il font).
Si rigenerano con `python3 design/build_feature_graphic.py` (servono `rsvg-convert` e Pillow); il marchio
arriva da `build_icon.py`, quindi segue ogni modifica all'icona. Per cambiare slogan o colori si modificano
`LANGS` e le costanti in cima allo script.

## Immagini promozionali

`promo/it-IT/` e `promo/en-US/`: sette immagini verticali 1080×2160, `.svg` + `.png` (RGB) per ciascuna.
`00-cover` è la copertina (icona, wordmark, slogan); le altre sei hanno titolo, sottotitolo e uno screenshot
di `screenshots/<lingua>/phone/` dentro una cornice telefono: `01-home`, `02-notification`, `03-history`,
`04-edit-day`, `05-statistics`, `06-dark`. Gradienti nei colori dell'icona, tranne `06-dark` (scuro).

Si rigenerano con `python3 design/build_promo.py` (servono `rsvg-convert`, Pillow e i font statici
`Inter-Black-static.ttf` / `Inter-SemiBold-static.ttf` in `~/Library/Fonts`, usati anche per misurare i titoli
e ridurli se escono dal canvas). Testi e colori sono in `TEXT` e `SLIDES` in cima allo script.

- Gli SVG **collegano** lo screenshot (`../../screenshots/...`), non lo incorporano: vanno aperti da dentro
  il repo. Il testo resta testo (font Inter), non tracciati.
- `rsvg-convert` 2.63 incorpora in silenzio un'immagine trasparente per i PNG catturati dal dispositivo; lo
  script lo aggira renderizzando una copia temporanea dell'SVG che punta a uno screenshot ripulito da Pillow.
  Controllare sempre il PNG a occhio dopo una modifica.
