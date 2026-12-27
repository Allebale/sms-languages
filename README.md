# SMS Launcher languages

The translations the SMS Launcher builds from the player's own disc: Super Mario Sunshine in Svenska,
Dansk and Norsk (bokmål), and Super Mario Eclipse in those and in Français, Deutsch, Español, Italiano,
Polski and Português (Brasil).

Each folder is one pack, named as the game plays it (`<code>` for Sunshine, `<code>-eclipse` for Eclipse):
`text.po` (the lines, in the game's places), `pictures/` (pictures drawn in the language, with an HD version
beside each), and for Eclipse `sunshine.json` (the lines and pictures Eclipse shares with Sunshine, which the
build takes from that language's Sunshine pack) and `build.txt`. `pl-eclipse/textures/` holds HD pictures of
the game's fonts with the Polish letters, for the HD texture pack.

No game text or pictures are stored here: the launcher fills them in from the player's disc and from the
Sunshine language packs while it builds a pack (scripts/install-language.py in the launcher).

## Releasing

1. Change the folders, raise `VERSION`, add a line to `RELEASE_NOTES.md`.
2. `python3 pack.py`: makes the zips in `dist/` and writes their MD5s to `catalog.json`. Commit `catalog.json`.
3. Push to main: the workflow zips the folders again, checks they match `catalog.json`, and releases them as
   `v<VERSION>`.
4. In the launcher's `src/language-packs.json`, point each changed pack's `buildUrl` at the new release and set
   its `md5` from `catalog.json`. A pack whose folder didn't change keeps its MD5, so players' installed packs
   stay; one whose MD5 changed is built again.

The zips are stored, not compressed, with a fixed date, so the same folders make the same zips anywhere.

## Tools

`tools/` holds what the translations were made with: drawing the pictures (make.py, make_eclipse.py,
pal_eclipse.py, render.py, tex.py), the HD Polish fonts (hd_polish_font.py), and the text (eclipse/, nordic/,
eclipse-languages/). See tools/README.md.

Fonts used for the pictures: Luckiest Guy, Nunito and Fredoka (SIL Open Font License).
The Polish HD fonts are made from the Super Mario Eclipse HiRes Texture Pack's fonts
(https://github.com/iZePlayzYT/SuperMarioEclipse-TexturePacks).
