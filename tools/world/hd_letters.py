#!/usr/bin/env python3
"""HD pictures of the fonts of the languages with letters of their own (uk, ru, el, ko, ja, zh, hi, ar, fa, tr, vi, th, cs), for the HD texture packs:
<lang>/textures/ and <lang>-eclipse/textures/, each named after the font sheet the build makes (the two games' fonts
are the same). The plain letters and buttons are the Super Mario Eclipse HiRes Texture Pack's
(https://github.com/iZePlayzYT/SuperMarioEclipse-TexturePacks), the language's own drawn anew from fonts/.

python3 hd_letters.py DUMPS HD FONTS [lang ...]
DUMPS: the pack's texture dumps (tex1_512x256_2e07a25ba44f339a_0.png and tex1_512x512_dc47a26e61d895bb_2.png), HD: its
pictures of the same names, FONTS: a built pack's files/data (any one-byte font made from the disc's: its layout)."""
import os
import sys

import numpy as np
from PIL import Image, ImageFont
from scipy.ndimage import distance_transform_edt

import make
from make import HERE, LANGS, ROOT, cell_of
import bfn
import gcdisc
import letters as L

K = 8           # times the game's
S = 24          # drawn at, then made smaller
SHEETS = {'standard': ('tex1_512x256_2e07a25ba44f339a_0', 'nintendo.szs/font/standard_fontex.bfn', 'std', 0),
          'demo': ('tex1_512x512_dc47a26e61d895bb_2', 'subtitle.szs/font/demo_font.bfn', 'sub', 2)}


def encode(png, fmt, w, h):
    """a dumped sheet (RGBA) back to the game's I4 / IA4 bytes"""
    a = np.asarray(Image.open(png).convert('RGBA')).astype(np.int32)
    out = bytearray()
    for by in range(0, h, 8 if fmt == 0 else 4):
        for bx in range(0, w, 8):
            if fmt == 0:
                b = a[by:by + 8, bx:bx + 8, 0] // 17
                out += (b[:, ::2] << 4 | b[:, 1::2]).astype(np.uint8).tobytes()
            else:
                b = a[by:by + 4, bx:bx + 8] // 17
                out += (b[:, :, 3] << 4 | b[:, :, 0]).astype(np.uint8).tobytes()
    return bytes(out)


def main():
    dumps, hd, fonts = sys.argv[1:4]
    for lang in sys.argv[4:] or [l for l, v in LANGS.items() if v]:
        V = LANGS[lang]
        made = {}
        for folder in (lang, lang + '-eclipse'):
            own = L.Letters(os.path.join(ROOT, folder))
            back = {c: u for u, c in own.codes.items()}
            out = os.path.join(ROOT, folder, 'textures')
            os.makedirs(out, exist_ok=True)
            for n in os.listdir(out):
                os.remove(os.path.join(out, n))
            for which, (name, path, key, fmt) in SHEETS.items():
                disc = bfn.Font(open(os.path.join(fonts, path), 'rb').read())
                at = disc.gly + 0x20
                disc.d[at:at + disc.sheet_size] = encode(os.path.join(dumps, name + '.png'), fmt, disc.sw, disc.sh)
                assert gcdisc.texture_name(fmt, disc.sw, disc.sh, bytes(disc.d[at:at + disc.sheet_size])) == name
                big = Image.open(os.path.join(hd, name + '.png')).convert('RGBA')
                k0, (cw, ch) = big.width // disc.sw, (disc.cw, disc.ch)
                if 'marks' not in V:
                    size, base = V[key]
                    face = ImageFont.truetype(os.path.join(HERE, 'fonts', V['font'] + '.ttf'), round(size * S), layout_engine=ImageFont.Layout.RAQM)
                cells = own.pictures(which)[3]

                def plain(code):
                    r, c = divmod(disc.index(code), disc.cols)
                    return big.crop((c * cw * k0, r * ch * k0, (c + 1) * cw * k0, (r + 1) * ch * k0)).resize((cw * K, ch * K), Image.BOX)

                def outlined(i):            # a light picture with the subtitles' outline round it
                    far_off = distance_transform_edt(np.asarray(i) < 128)
                    return Image.fromarray(np.maximum(np.clip((2.3 * K - far_off) * 255, 0, 255), np.asarray(i)).astype(np.uint8))

                def marked(code):           # the disc's letter with a mark on it (letters.py's "on")
                    base, first, down = own.on[which][back[code]]
                    p = np.asarray(plain(base.encode('cp1252')[0])).astype(np.uint8)
                    light = p[..., 0].copy()
                    light[:first * K] = 0
                    light = np.roll(light, down * K, 0)
                    mark = np.asarray(make.mark_view(key, back[code], cw, ch, S).resize((cw * K, ch * K), Image.BOX))
                    i = Image.fromarray(np.maximum(light, mark))
                    return Image.merge('RGBA', (i, i, i, outlined(i) if which == 'demo' else i))

                def drawn(code):
                    if 'marks' in V:
                        return marked(code)
                    if (which, back[code], cells[code][0]) not in made:
                        v = cell_of(lang, back[code], face, base, cw, ch, which == 'demo', S, cells[code][0], True)
                        i = v.resize((cw * K, ch * K), Image.BOX)
                        a = i
                        if which == 'demo':     # its outline, round it
                            a = outlined(i)
                        made[(which, back[code], cells[code][0])] = Image.merge('RGBA', (i, i, i, a))
                    return made[(which, back[code], cells[code][0])]

                font = bfn.Font(own.font(disc, which))
                at = font.gly + 0x20
                if own.two_byte:
                    order = [plain(c) for c in list(range(32, 127)) + [0xA5]] + [drawn(c) for c in sorted(cells)]
                    sheets = -(-len(order) // (font.cols * font.rows))
                    ims = [Image.new('RGBA', (font.sw * K, font.sh * K)) for _ in range(sheets)]
                    for g, cell in enumerate(order):
                        n, k = divmod(g, font.cols * font.rows)
                        r, c = divmod(k, font.cols)
                        ims[n].paste(cell, (c * cw * K, r * ch * K))
                else:
                    ims = [big.resize((disc.sw * K, disc.sh * K), Image.BOX)]
                    for code in cells:
                        r, c = divmod(font.index(code), font.cols)
                        ims[0].paste(drawn(code), (c * cw * K, r * ch * K))
                total = 0
                for n, im in enumerate(ims):
                    d = bytes(font.d[at + n * font.sheet_size:at + (n + 1) * font.sheet_size])
                    p = os.path.join(out, gcdisc.texture_name(fmt, font.sw, font.sh, d) + '.png')
                    # (16 shades are the game's 16: 64 here keep the edges smooth and the files small)
                    im = Image.fromarray((np.asarray(im).astype(np.int32) * 63 // 255 * 255 // 63).astype(np.uint8))
                    im.save(p, optimize=True)
                    total += os.path.getsize(p)
                print(folder, which, len(ims), 'sheets', total // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main()
