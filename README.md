# Captain's Count

The computer version of Captain's Count, the counting game: count your crew, beat the monsters,
build the rocket. It's the same game as the Android tablet app, built as a web page that can be
installed like an app and played offline.

It's set up the same way as Witchy Words, Rummikub and Hand & Foot: hosted on GitHub Pages,
with `index.html` at the top of the repo. This `index.html` isn't written by hand. It's built
from the game's project folder (`captains-count`, next to this one), and it has the whole game
inside it: code, your drawings and all your recordings (a few MB).

**Play it at https://amdelaney95-ux.github.io/Captain-s-Count-PWA/** (this repository is
`amdelaney95-ux/Captain-s-Count-PWA`).

---

## Setup (once, about 5 minutes)

Double-click **`build-pwa.bat`** in the **`captains-count`** project folder. The first time it:

1. builds the game into this folder (and creates the folder if it isn't there yet), then
2. runs **`setup-github.bat`** from this folder, which connects it to GitHub and uploads it.

`setup-github.bat` uses the repository `amdelaney95-ux/Captains-Count` (press Enter to accept,
or paste a different address).

- **If the GitHub CLI (`gh`) is installed and signed in**, it creates the public repository and
  turns on GitHub Pages by itself.
- **Otherwise** it opens GitHub's "new repository" page with the name filled in. Create it as
  **public** and **empty** (no README, no .gitignore, no license; this folder already has them),
  come back to the window and press a key. After the upload it opens the repo's
  **Settings → Pages** page: Source *Deploy from a branch*, branch `main`, folder `/ (root)` →
  **Save**.

The first upload may open a browser window to sign in to GitHub. A minute or two later the game
is live at `https://amdelaney95-ux.github.io/<repository name>/`: for this one,
`https://amdelaney95-ux.github.io/Captain-s-Count-PWA/`.

### Install it on the computer

Open the site in **Chrome** or **Edge** and click the install icon at the right end of the
address bar (or the browser menu → *Install Captain's Count* / *Apps → Install this site as an
app*). It gets its own window, a Start menu and taskbar icon, and works without internet once
it's been opened online once.

The game scales to fill the window, and **F11** makes it full screen. A mouse click works like a
tap; a touchscreen laptop works too.

---

## Updating it

After the game changes (in the `captains-count` folder), double-click **`build-pwa.bat`** in
**that** folder again. It rebuilds `index.html` here, shows what changed, and asks before
uploading to GitHub. The website updates a minute or two later, and an installed copy picks up
the new version the next time it's opened with internet.

New recordings and drawings dropped into the project's `public\assets` folders are included
automatically.

Don't edit `index.html` here by hand; the next build replaces it. Everything else in this
folder (manifest, service worker, icons, this README) is kept as is.

## Things to know

- **Progress is saved in the browser** on that computer (each captain, rockets, stars, medals,
  stickers, Practice Pond). It's separate from the tablet's progress, and separate between Chrome
  and Edge. Clearing the browser's site data for this site erases it.
- **Sound:** browsers don't allow sound until the page has been clicked once, so the very first
  line may be silent; everything after the first click talks normally. Lines without a recording
  use the computer's built-in voice.
- **Grown-ups screen:** hold the gear (top-left of base camp) for 3 seconds, same as the tablet.

---

## How it's built

| File | What it is |
|---|---|
| `index.html` | The whole game, built by `build-pwa.bat` / `npm run pwa` in the game project (Phaser 3 + Vite, one file with everything inlined). Its `<meta name="captains-count-version">` says which version it is |
| `manifest.webmanifest` | App name, colors and icons for installing |
| `sw.js` | Offline support: network first, falling back to the saved copy (same strategy as Witchy Words) |
| `icon-*.png`, `apple-touch-icon.png` | App icons, drawn from the game's own rocket and crew |
| `setup-github.bat` | One-time: connects this folder to GitHub and uploads it |
| `tests/` | Checks the site in a real browser, including offline |

## Testing

```bash
bash tests/run-all.sh     # syntax checks, then the browser test
python3 tests/e2e.py      # just the browser test
```

The browser test needs Playwright (`pip install playwright && playwright install chromium`).
It serves this folder on a local web server and checks: the manifest and icons, that the game
starts and the Play button works, that the service worker takes over, that the game still opens
with the network switched off, and that progress survives a reload. Screenshots land in
`tests/shots/`.
