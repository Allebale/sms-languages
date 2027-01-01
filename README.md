# SMS Launcher languages

The translations the SMS Launcher builds from the player's own disc: Super Mario Sunshine in Svenska,
Dansk and Norsk (bokmål), and Super Mario Eclipse in those and in Français, Deutsch, Español, Italiano,
Polski and Português (Brasil). Both games also in Suomi, Українська, Русский, 한국어, 日本語, 简体中文, हिन्दी, العربية, فارسی, Türkçe,
Bahasa Indonesia, Íslenska, Ελληνικά, Tiếng Việt, ไทย, Čeština, Brainrot (`en-rot`) and Pirate
English (`en-arr`), Kiswahili, Nederlands, বাংলা, தமிழ், Hungarian, Romanian, with their pictures.

Each folder is one pack, named as the game plays it (`<code>` for Sunshine, `<code>-eclipse` for Eclipse):
`text.po` (the lines, in the game's places), `pictures/` (pictures drawn in the language, with an HD version
beside each), and for Eclipse `sunshine.json` (the lines and pictures Eclipse shares with Sunshine, which the
build takes from that language's Sunshine pack) and `build.txt`. `pl-eclipse/textures/` holds HD pictures of
the game's fonts with the Polish letters, for the HD texture pack.

No game text or pictures are stored here: the launcher fills them in from the player's disc and from the
Sunshine language packs while it builds a pack.

`builder/` is what builds them: `build.py` and the translation kit (`builder/translation-kit/`). The launcher's
install-language.py downloads the builder's zip from the same release (its MD5 pinned in the launcher's
`src/language-packs.json`, as `builder`), and its `build()` downloads the pack's zip, checks it, and builds it
from the disc into the game's mods/languages/<code>.

Their `textures/` hold the HD pictures of those letters (`tools/world/hd_letters.py`): make them again whenever `letters.json` or a
`.letters` file changes, as each is named after the font sheet the build makes.

## Releasing

1. Change the folders, raise `VERSION`, add a line to `RELEASE_NOTES.md`.
2. `python3 pack.py`: makes the zips in `dist/` and writes their MD5s to `catalog.json`. Commit `catalog.json`.
3. Push to main: the workflow zips the folders again, checks they match `catalog.json`, and releases them as
   `v<VERSION>`.
4. In the launcher's `src/language-packs.json`, point `builder` and each pack's `buildUrl` at the new release and
   set their `md5`s from `catalog.json`. A pack whose folder didn't change keeps its MD5, so players' installed packs
   stay; one whose MD5 changed is built again.

The zips are stored, not compressed, with a fixed date, so the same folders make the same zips anywhere.

`uk`, `ru`, `ar`, `fa`, `tr`, `ko`, `ja`, `zh` and `hi` have letters the game's fonts lack: `letters.json`, `standard.letters` and
`demo.letters` are theirs (builder/translation-kit/letters.py). Korean, Japanese, Chinese and Hindi make the game's fonts two-byte ones, as
the Japanese game's are. Turkish's six are the disc's own letters with marks put on them while the pack is built ("on" in
`letters.json`). These languages, `fi`, `is` and `id` are made by `tools/world/make.py` from `tools/world/text/<code>.txt`
(Japanese lines are broken between phrases by budoux, Chinese ones between words by jieba: `pip install budoux jieba`).

## Tools

`tools/` holds what the translations were made with: drawing the pictures (make.py, make_eclipse.py,
pal_eclipse.py, render.py, tex.py), the HD Polish fonts (hd_polish_font.py), and the text (eclipse/, nordic/,
eclipse-languages/). See tools/README.md.

Letters: Balsamiq Sans, Jua, M PLUS Rounded 1c, Noto Sans SC, Baloo 2, Baloo Da 2, Baloo Thambi 2 and Baloo Bhaijaan 2 (SIL Open Font License).
Fonts used for the pictures: Luckiest Guy, Nunito and Fredoka, and in tools/world_pictures.py Rubik, Bagel Fat One, Nanum
Gothic, Mochiy Pop One, M PLUS Rounded 1c, ZCOOL KuaiLe, Noto Sans SC, Baloo 2, Noto Sans Devanagari, Lalezar and Cairo (SIL Open Font License). The words on them are there too.
The Polish HD fonts are made from the Super Mario Eclipse HiRes Texture Pack's fonts
(https://github.com/iZePlayzYT/SuperMarioEclipse-TexturePacks).
