<p align="center">
  <img src="docs/poster/mare-nostrum-1600-poster.png" alt="Mare Nostrum 1600 poster" width="480">
</p>

# Mare Nostrum 1600

A sailing, trading and privateering game set in the seas of Europe and the Mediterranean around the year 1600.
You start with one small ship and end your career wherever your deeds take you: from beggar to merchant,
from admiral to Doge.

The whole game is a single HTML file. It is original work, inspired by the classic pirate games, and uses
no code, text, graphics or music from them.

## Screenshots

| Title | At sea | In port |
| --- | --- | --- |
| ![Title screen](docs/screenshots/title.jpg) | ![Sailing off Crete](docs/screenshots/sailing.jpg) | ![The port of Candia](docs/screenshots/port.jpg) |

## Features

- **Sail** with changing wind, storms, sea ice in the Baltic, river navigation and tolls.
- **Navigate** with period instruments and a noon sun sight.
- **Trade** 21 goods between more than 400 ports.
- **Choose** one of 16 nations, orders, leagues and clans, each with its own perk and personal story.
- **Fight** broadside sea battles, deck duels, assaults on towns and night-time sneak raids.
- **Serve** governors, hold letters of marque, hunt famous captains and dig for treasure.
- **Live a career:** ranks and titles, a fleet, estates, loans and debts, marriage, retirement and a hall of fame.
- **Play as a man or a woman**, on four difficulty levels.
- **Three display modes:** Fine, Retro and Oil painting (chosen in Options).

## Languages

Greek, English, Italian, Spanish, French, Polish, Turkish, Swedish, Russian, Chinese (Simplified) and Arabic.
Press `L` to switch. Translations other than Greek and English have not been reviewed by native speakers,
and most person and port names are not translated.

## Play

### Windows and Mac

Download `Mare_Nostrum_1600-*-Windows-Mac.zip` from the [releases page](../../releases), unzip it and double-click
`Play (Windows).bat` or `Play (Mac).command`. `README.txt` inside explains the security warning you get the first time.
With Python 3 installed, saves are kept in `.marenostrum-hd` in your home folder.

### Linux AppImage

Download it from the [releases page](../../releases), then:

```bash
chmod +x Mare_Nostrum_1600_HD-*-x86_64.AppImage
./Mare_Nostrum_1600_HD-*-x86_64.AppImage
```

It needs `python3` and a browser. It opens in its own window with Chromium, Chrome or a similar browser,
and otherwise in Firefox or your default browser (`--firefox`, `--browser`). Saves are kept in `~/.marenostrum-hd/`.

### From the source

Open `index.html` in Firefox or Chrome. No installation or internet connection is needed.
The `oil/` folder holds the pictures of the Oil mode; the game also runs without it.

Opened as a file, the browser may not keep your saves reliably. To play through the small local server instead:

```bash
python3 packaging/appimage/mn1600-server.py --dir .
```

and open <http://localhost:8000/index.html>.

## Controls

| Where | Keys |
| --- | --- |
| At sea | `A`/`D` steer, `W`/`S` sails, `Enter` enter port, `X` attack town, `Q` sun sight, `R` landing party |
| Charts and log | `V` ship's chart, `J` captain's log, `T` treasure maps, `M` minimap |
| Sea battle | `A`/`D` steer, `W`/`S` sails, `Q`/`E` fire |
| Duel | `Q`/`A`/`Z` attack high / middle / low, `E`/`D`/`C` parry |
| General | `H` help, `L` language, `P` pause, `Esc` menu |

## Building the AppImage

```bash
packaging/appimage/build.sh /path/to/appimagetool-x86_64.AppImage
```

## License

[MIT License](LICENSE), © 2026 Michalis Sofopoulos. The embedded EB Garamond font is not covered by it: it stays under the
[SIL Open Font License 1.1](docs/OFL-EBGaramond.txt).

## Credits

- Created by Michail Sofopoulos.
- [EB Garamond](https://github.com/google/fonts/tree/main/ofl/ebgaramond) font (SIL Open Font License).
- Coastlines and rivers: [Natural Earth](https://www.naturalearthdata.com/) (public domain).
- Elevation: ETOPO 2022, NOAA (public domain).
