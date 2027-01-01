#!/usr/bin/env python3
"""Suomi, Íslenska, Bahasa Indonesia, Türkçe, Українська, Русский, 한국어, 日本語, 简体中文, हिन्दी, العربية, فارسی, Ελληνικά, Tiếng Việt, ไทย and Čeština: text/<lang>.txt (one line a message of source.txt: its
number|the translation, ⏎⏎ between paragraphs) into <lang>/ and <lang>-eclipse/: text.po (its lines fitted to the
game's boxes by the letters' own widths) and, for the languages whose letters the game's fonts lack, their letters
(translation-kit/letters.py), drawn from the free fonts in fonts/ (OFL).

python3 make.py US_FONTS [lang ...]
US_FONTS: a folder with the disc's data/nintendo.szs/font/standard_fontex.bfn and data/subtitle.szs/font/demo_font.bfn
(for the plain letters' widths; nothing of them goes into the translations).
English lines are not in the .po files: each msgid is the MD5 of the line it translates."""
import hashlib, json, math, os, re, struct, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'builder', 'translation-kit'))
from bfn import Font                                            # noqa: E402
from make_translation_pack import parse_po                      # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont        # noqa: E402

LANGS = {
    # script; for each font (standard 20 px, subtitles 30 px): size, baseline
    'fi': None,
    'uk': dict(font='cyrillic-balsamiq', std=(18.5, 18.0), sub=(24.5, 26.4)),
    'ru': dict(font='cyrillic-balsamiq', std=(18.5, 18.0), sub=(24.5, 26.4)),
    'ar': dict(font='arabic-baloo-bhaijaan2', std=(17.0, 14.5), sub=(23.0, 20.5)),
    'ko': dict(font='korean-jua', std=(17.5, 16.6), sub=(24.0, 23.6), two_byte=True),
    'ja': dict(font='japanese-mplus-rounded-1c', std=(17.5, 16.3), sub=(24.0, 23.4), two_byte=True),
    'zh': dict(font='chinese-noto-sans-sc', std=(16.9, 16.1), sub=(23.4, 23.0), two_byte=True),
    'hi': dict(font='devanagari-baloo2', std=(15.0, 15.2), sub=(21.0, 21.5), two_byte=True),
    'bn': dict(font='bengali-baloo-da2', std=(15.5, 15.2), sub=(21.5, 21.5), two_byte=True),
    'ta': dict(font='tamil-baloo-thambi2', std=(12.8, 15.0), sub=(18.5, 21.0), two_byte=True),
    'el': dict(font='greek-mplus-rounded-1c', std=(17.6, 17.6), sub=(23.6, 25.8)),
    'is': None,
    'id': None,
    'en-rot': None,
    'en-arr': None,
    'sw': None,
    'nl': None,
    'et': None,
    'fa': dict(font='arabic-baloo-bhaijaan2', std=(17.0, 14.5), sub=(23.0, 20.5)),
    'th': dict(font='thai-mali', std=(16.6, 15.6), sub=(23.0, 22.5), two_byte=True),
    # the disc's own letters with marks on them (letters.py's "on"), in the places Windows-1254 has them
    'tr': dict(marks={'Ğ': 0xD0, 'İ': 0xDD, 'Ş': 0xDE, 'ğ': 0xF0, 'ı': 0xFD, 'ş': 0xFE}),
    # (Czech: in places of letters it has no use for)
    'cs': dict(marks={'č': 0xE8, 'Č': 0xC8, 'ď': 0xEF, 'Ď': 0xCF, 'ě': 0xEC, 'Ě': 0xCC, 'ň': 0xF2, 'Ň': 0xD2, 'ř': 0xF8, 'Ř': 0xD8,
                      'ť': 0xFB, 'Ť': 0xDB, 'ů': 0xF9, 'Ů': 0xD9}),
    'hu': dict(marks={'ő': 0xF5, 'Ő': 0xD5, 'ű': 0xFB, 'Ű': 0xDB}),
    'ro': dict(marks={'ă': 0xE3, 'Ă': 0xC3, 'ș': 0xBA, 'Ș': 0xAA, 'ț': 0xFE, 'Ț': 0xDE}),
    'sk': dict(marks={'č': 0xE8, 'Č': 0xC8, 'ď': 0xEF, 'Ď': 0xCF, 'ň': 0xF2, 'Ň': 0xD2, 'ť': 0xFB, 'Ť': 0xDB, 'ľ': 0xBE, 'Ľ': 0xBC,
                      'ĺ': 0xE5, 'Ĺ': 0xC5, 'ŕ': 0xE0, 'Ŕ': 0xC0}),
    'hr': dict(marks={'č': 0xE8, 'Č': 0xC8, 'ć': 0xE6, 'Ć': 0xC6, 'đ': 0xF0, 'Đ': 0xD0}),
    'sl': dict(marks={'č': 0xE8, 'Č': 0xC8}),
    'bg': dict(font='cyrillic-balsamiq', std=(18.5, 18.0), sub=(24.5, 26.4)),
}
# Vietnamese: in the places its own letters that the disc has (àáâã...) leave; the seven capitals that hardly occur have none
VIETNAMESE = 'ăắằẳẵặấầẩẫậảạđẻẽẹếềểễệỉĩịỏọốồổỗộơớờởỡợủũụưứừửữựỳỷỹỵ'
_theirs = [u for u in VIETNAMESE + VIETNAMESE.upper() if u not in 'ẲẴỠỲỶỸỴ']
LANGS['vi'] = dict(marks=dict(zip(_theirs, (c for c in range(0x80, 0x100) if c != 0xA5 and chr(c) not in 'àáâãèéêìíòóôõùúýÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝ'))))
assert len(LANGS['vi']['marks']) == len(_theirs)

RTL = ('ar', 'fa')                          # Arabic letters
# letters no line of the games has, but the launcher's mods and levels do (Christmas Additions' speech balloons)
EXTRA = {'th': 'ขิ ว่ำ ตุ๊ ฬิ ลฟ์'}
SCALE = 6
NO_SPACES = ('ja', 'zh')                    # written without spaces between words (Thai too, but with them between phrases)

# ---- letters ---------------------------------------------------------------------------------------------

HINDI = re.compile('(?:[\u0915-\u0939]\u093c?\u094d)*[\u0915-\u0939]\u093c?(?:\u094d|[\u093e-\u094c])?[\u0900-\u0903]*'
                   '|[\u0904-\u0914][\u0900-\u0903]*')
THAI = re.compile('[\u0e01-\u0e2e][\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]*\u0e33?')     # a consonant with what is over and under it
ZWJ = '\u200d'
# Bengali and Tamil: the vowel signs beside a letter are letters of their own (so no cell is wider than the game's), the ones
# before it put there (as drawn()): raw glyphs, not shaped (a sign alone would get a dotted circle)
BENGALI = re.compile('(?:[\u0995-\u09b9\u09ce\u09dc-\u09df\u09f0\u09f1]\u09bc?\u09cd)*[\u0995-\u09b9\u09ce\u09dc-\u09df\u09f0\u09f1]\u09bc?\u09cd?[\u09c1-\u09c4\u0981]*'
                     '|[\u0985-\u0994\u09e0](?:\u09cd\u09af)?\u0981?')
TAMIL = re.compile('\u0b95\u0bcd\u0bb7[\u0bbf-\u0bc2\u0bcd]?|\u0bb8\u0bcd\u0bb0\u0bc0|[\u0b95-\u0bb9][\u0bbf-\u0bc2\u0bcd]?')
SIGNS = {'bn': '\u09be\u09bf\u09c0\u09c7\u09c8\u09d7\u0982\u0983', 'ta': '\u0bbe\u0bc6\u0bc7\u0bc8\u0bd7'}
_BN = re.compile('(' + BENGALI.pattern.split('|[')[0].rsplit('[\u09c1', 1)[0] + ')([\u09be-\u09cc])(\u0981?)')
_TA = re.compile('(\u0b95\u0bcd\u0bb7|[\u0b95-\u0bb9])([\u0bc6-\u0bc8\u0bca-\u0bcc])')


def signs_put(lang, s):
    """The signs before and after a letter split from it, each where it is drawn."""
    if lang == 'bn':
        before, after = {0x9bf: '\u09bf', 0x9c7: '\u09c7', 0x9c8: '\u09c8', 0x9cb: '\u09c7', 0x9cc: '\u09c7'}, {0x9be: '\u09be', 0x9c0: '\u09c0', 0x9cb: '\u09be', 0x9cc: '\u09d7'}
        return _BN.sub(lambda m: before.get(ord(m[2]), '') + m[1] + (m[2] if 0x9c1 <= ord(m[2]) <= 0x9c4 else '') + m[3] + after.get(ord(m[2]), ''), s)
    before, after = {0xbca: '\u0bc6', 0xbcb: '\u0bc7', 0xbcc: '\u0bc6'}, {0xbca: '\u0bbe', 0xbcb: '\u0bbe', 0xbcc: '\u0bd7'}
    return _TA.sub(lambda m: before.get(ord(m[2]), m[2]) + m[1] + after.get(ord(m[2]), ''), s)


def letters_in(lang, text):
    """The text cut into the pieces a letter picture is made of."""
    if lang in ('hi', 'th', 'bn', 'ta'):
        out, pos = [], 0
        for m in {'hi': HINDI, 'th': THAI, 'bn': BENGALI, 'ta': TAMIL}[lang].finditer(text):
            out += list(text[pos:m.start()]) + [m.group(0)]
            pos = m.end()
        return out + list(text[pos:])
    return list(text)


TRIMMED = '、。，．・：；！？…「」『』（）〜“”‘’《》·'   # Japanese and Chinese marks: as wide as their ink, not a whole letter


def drawn(lang, unit):
    """(text, direction) that draws a piece."""
    if lang not in RTL:
        return unit, 'ltr'
    d = unicodedata.decomposition(unit)
    m = re.match(r'<(\w+)> (.+)', d)
    if not m:
        return unit, 'rtl'
    base = ''.join(chr(int(x, 16)) for x in m.group(2).split())
    return {'isolated': base, 'initial': base + ZWJ, 'medial': ZWJ + base + ZWJ, 'final': ZWJ + base}[m.group(1)], 'rtl'


def cell_of(lang, unit, face, base, cw, ch, outlined, S=SCALE, kern=None, big_view=False):
    """(kerning, width, I, A) of a piece's picture; big_view: its light alone, S times as big (hd_letters.py), at the
    kerning the game's own has."""
    text, direction = drawn(lang, unit)
    if unit in SIGNS.get(lang, ''):
        face, direction = ImageFont.truetype(face.path, face.size, layout_engine=ImageFont.Layout.BASIC), None
    adv = face.getlength(text, direction=direction) / S
    given, moved = kern, 0
    if lang in NO_SPACES and unit in TRIMMED:
        ink = face.getbbox(text, anchor='ls')
        moved = 1.0 - ink[0] / S
        adv = (ink[2] - ink[0]) / S + 2.0
    elif lang in NO_SPACES and unit == '\u3000':
        adv /= 2
    pad = 4 if outlined else 2
    big = Image.new('L', ((cw + 12) * S, (ch + 20) * S), 0)
    top = 10
    ImageDraw.Draw(big).text((round((pad + 2 + moved) * S), round((top + base) * S)), text, font=face, fill=255, anchor='ls', direction=direction)
    bb = big.getbbox()
    if not bb:
        return Image.new('L', (cw * S, ch * S)) if big_view else (0, max(1, round(adv)), Image.new('L', (cw, ch)), Image.new('L', (cw, ch)))
    edge = 2.6 if outlined else 0.4                  # room for the outline
    # too tall for the cell: moved, then what is under the line or over the letters pressed together
    y0, y1 = bb[1] / S - top, bb[3] / S - top
    lo, hi = edge, ch - edge
    if lang == 'th' and (y1 > hi or y0 < lo):        # the consonant as it is: only the marks over and under it pressed together
        body = (base + face.getbbox('บ', anchor='ls')[1] / S - 0.2, base + 0.4)
        flat = Image.new('L', big.size, 0)
        for a0, a1, b0, b1 in ((min(y0, body[0]), body[0], max(lo, y0), body[0]), body * 2, (body[1], max(y1, body[1]), body[1], min(hi, max(y1, body[1])))):
            a0, a1, b0, b1 = (round((v + top) * S) for v in (a0, a1, b0, b1))
            if a1 > a0 and b1 > b0:
                flat.paste(big.crop((0, a0, big.width, a1)).resize((big.width, b1 - b0), Image.LANCZOS), (0, b0))
        big, bb = flat, flat.getbbox()
    elif y1 > hi or y0 < lo:
        ink = big.crop((0, bb[1], big.width, bb[3]))
        if y1 - y0 <= hi - lo and (y1 - hi <= 1.2 if y1 > hi else lo - y0 <= 1.2):
            ny0 = y0 - (y1 - hi) if y1 > hi else lo
            ny1 = ny0 + (y1 - y0)
        else:
            ny0, ny1 = max(y0 - (1.0 if y1 > hi and y0 - 1.0 >= lo else 0), lo), min(y1 + (1.0 if y0 < lo and y1 + 1.0 <= hi else 0), hi)
            ink = ink.resize((big.width, max(1, round((ny1 - ny0) * S))), Image.LANCZOS)
        big = Image.new('L', big.size, 0)
        big.paste(ink, (0, round((ny0 + top) * S)))
        bb = big.getbbox()
    # the origin's place in the cell: as far left as the ink (and its outline) allows
    left = bb[0] / S - (pad + 2)
    kern = max(0, -int(left // 1) + (3 if outlined else 1)) if given is None else given
    width = max(1, round(adv))
    wide = bb[2] / S - (pad + 2) + kern + (2.5 if outlined else 0.3)
    if wide > cw:                                    # too wide: pressed together
        k = (cw - kern - (2.5 if outlined else 0.3)) / (bb[2] / S - (pad + 2))
        ox = (pad + 2) * S
        ink = big.crop((ox, 0, big.width, big.height))
        ink = ink.resize((max(1, round(ink.width * k)), ink.height), Image.LANCZOS)
        rest = big.crop((0, 0, ox, big.height))
        big = Image.new('L', big.size, 0)
        big.paste(rest, (0, 0))
        big.paste(ink, (ox, 0))
        width = max(1, round(adv * k))
    x0 = (pad + 2 - kern) * S
    view = big.crop((x0, top * S, x0 + cw * S, (top + ch) * S))
    if big_view:
        return view
    small = lambda im: im.resize((cw, ch), Image.BOX)
    I = small(view)
    if not outlined:
        return kern, width, I, I
    r = int(2.1 * S)
    return kern, width, I, small(view.filter(ImageFilter.MaxFilter(2 * r + 1)))


# Turkish marks. For each font: letter: (the disc's letter, its first row kept, rows moved down, the mark's lines: (width,
# points in the cell's dots))
def _breve(x, y, w, h, thick):
    return [(thick, [(x + w * (t / 8 - 1), y + h * (1 - (t / 8 - 1) ** 2)) for t in range(17)])]


MARKS = {
    'std': {'ğ': ('g', 0, 0, _breve(8.0, 4.3, 2.6, 1.6, 1.7)), 'Ğ': ('G', 0, 0, _breve(9.2, 0.9, 2.7, 1.6, 1.7)),
            'ş': ('s', 0, -2, [(2.2, [(8.6, 16.6), (8.3, 17.6), (7.5, 18.6)])]),
            'Ş': ('S', 0, -2, [(2.2, [(8.4, 16.6), (8.1, 17.6), (7.3, 18.6)])]),
            'ı': ('i', 8, 0, []), 'İ': ('I', 0, 0, [(3.0, [(6.6, 2.0), (6.61, 2.0)])])},
    'sub': {'ğ': ('g', 0, 0, _breve(14.4, 5.6, 3.6, 2.2, 2.2)), 'Ğ': ('G', 0, 0, _breve(17.0, 2.9, 3.8, 2.2, 2.2)),
            'ş': ('s', 0, -3, [(3.0, [(11.6, 22.8), (11.2, 24.6), (10.0, 26.0)])]),
            'Ş': ('S', 0, -3, [(3.0, [(11.6, 22.0), (11.2, 24.4), (10.0, 26.0)])]),
            'ı': ('i', 13, 0, [(2.4, [(10.6, 14.9), (11.4, 14.9)])]), 'İ': ('I', 0, 0, [(3.6, [(13.2, 4.0), (13.21, 4.0)])])},
}


# Czech and Vietnamese marks. For each font: a letter's middle, the marks' heights over small letters and capitals, how big they
# are, how far a letter goes up for a dot under it, the dot's height
MIDDLE = {'std': dict(a=8.2, e=8.2, i=6.5, o=8.5, u=8.0, y=7.6, c=8.0, r=8.0, n=8.2, A=9.3, E=8.2, I=6.5, O=9.0, U=8.4, Y=8.3, C=9.2, R=8.2, N=8.5, T=8.5, D=8.0),
          'sub': dict(a=13.8, e=14.4, i=12.4, o=14.0, u=14.2, y=13.6, c=14.4, r=13.4, n=13.8, A=15.8, E=15.2, I=12.8, O=16.0, U=15.2, Y=15.0, C=16.2, R=15.0, N=15.6, T=14.0, D=15.0)}
PLACE = {'std': dict(low=5.9, high=2.3, size=1.0, up=1, dot=18.9, thick=1.7), 'sub': dict(low=9.4, high=5.6, size=1.35, up=2, dot=27.3, thick=2.3)}


def _mark(kind, x, y, z, thick):
    """A mark's lines, its middle at x, y; z: its size."""
    at = lambda *pts: [(x + a * z, y + b * z) for a, b in pts]
    if kind == 'breve':
        return [(thick, at(*((2.5 * (t / 8 - 1), -0.9 + 1.7 * (1 - abs(t / 8 - 1) ** 3)) for t in range(17))))]
    return [(thick, {'acute': at((-1.2, 1.0), (1.4, -0.8)), 'grave': at((1.2, 1.0), (-1.4, -0.8)), 'caron': at((-2.3, -1.0), (0, 0.8), (2.3, -1.0)),
                     'tilde': at((-2.8, 0.7), (-1.9, -0.5), (-0.9, -0.5), (0.9, 0.5), (1.9, 0.5), (2.8, -0.7)),
                     'hook': at((-1.1, -1.4), (0.2, -1.9), (1.1, -1.2), (0.9, -0.4), (0.0, 0.2), (0.0, 1.1)),
                     'ring': at(*((1.5 * math.cos(t * math.pi / 8), 1.5 * math.sin(t * math.pi / 8)) for t in range(17))),
                     'dot': at((0, 0), (0.01, 0))}[kind])]


def _czech_marks(key):
    P, M, out = PLACE[key], MIDDLE[key], {}
    for u in 'čěňřČĎĚŇŘŤ':
        b = unicodedata.normalize('NFD', u)[0]
        out[u] = (b, 0, 0, _mark('caron', M[b], P['high'] + 0.1 if b.isupper() else P['low'], P['size'], P['thick']))
    for u, b in (('ů', 'u'), ('Ů', 'U')):
        out[u] = (b, 0, 0, _mark('ring', M[b], P['high'] - 0.1 if b.isupper() else P['low'] - 0.3, P['size'], P['thick'] * 0.72))
    for u, b, x, y in (('ď', 'd', 14.4, 5.6), ('ť', 't', 10.6, 5.6)) if key == 'std' else (('ď', 'd', 23.6, 9.6), ('ť', 't', 17.6, 9.6)):
        z = P['size']
        out[u] = (b, 0, 0, [(P['thick'], [(x, y), (x - 0.1 * z, y + 0.8 * z), (x - 0.8 * z, y + 2.2 * z)])])
    return out


TONES = {'\u0301': 'acute', '\u0300': 'grave', '\u0309': 'hook', '\u0303': 'tilde', '\u0323': 'dot'}
HORN = {'std': dict(o=(12.8, 10.2), u=(12.6, 9.8), O=(14.8, 6.4), U=(14.5, 6.4)), 'sub': dict(o=(19.4, 14.8), u=(19.6, 14.4), O=(22.4, 11.4), U=(21.6, 11.2))}


def _vietnamese_marks(key):
    P, M, out = PLACE[key], MIDDLE[key], {}
    z, thick = P['size'], P['thick']
    for u in VIETNAMESE:
        for u in (u, u.upper()):
            if u in 'đĐ':
                bar = [(8.6, 7.3), (14.6, 7.3)] if key == 'std' else [(16.0, 11.4), (23.4, 11.4)]
                out[u] = ('d', 0, 0, [(thick * 0.85, bar)]) if u == 'đ' else ('Ð', 0, 0, [])
                continue
            b, *rest = unicodedata.normalize('NFD', u)
            big, tone = b.isupper(), next((TONES[c] for c in rest if c in TONES), None)
            x, y = M[b], P['high'] if big else P['low']
            on, first, down, lines = b, 0, 0, []
            if tone == 'dot':
                down = -P['up']
                lines += _mark('dot', x + (3.2 * z if b in 'y' else 0) - (1 if key == 'sub' else 0), P['dot'] - (0.4 if b in 'y' else 0), z, thick * 1.2)
            if '\u0302' in rest:                                  # a circumflex, the disc's: the tone beside it, a tilde over it
                on = unicodedata.normalize('NFC', b + '\u0302')
                if tone == 'tilde':
                    if big:
                        down = 1
                    lines += _mark(tone, x + 0.4, y - (1.5 if big else 3.6) * z, z * 0.85, thick * 0.8)
                elif tone in ('acute', 'hook'):
                    lines += _mark(tone, x + 4.6 * z, y - (0.3 if big else 2.2) * z, z * 0.85, thick * 0.85)
                elif tone == 'grave':
                    lines += _mark(tone, x - 3.6 * z, y - (0.3 if big else 2.2) * z, z * 0.85, thick * 0.85)
            elif '\u0306' in rest:                                # a breve, the tone over it (a capital's beside it)
                lines += _mark('breve', x, y + down + (0.2 if big else 0.5), z, thick * 0.9)
                if tone not in (None, 'dot'):
                    side = {'acute': 4.4, 'hook': 4.4, 'grave': -4.4, 'tilde': 0}[tone] if big else 0
                    if big and tone == 'tilde':
                        down = 1
                        lines = _mark('breve', x, y + 1.2, z, thick * 0.8)
                    lines += _mark(tone, x + side * z, y - (0.2 if side else 1.6 if big else 2.9) * z, z * 0.85, thick * 0.85)
            elif tone not in (None, 'dot'):
                if unicodedata.normalize('NFC', b + rest[-1]) in 'áàãéèíìóòõúùýÁÀÃÉÈÍÌÓÒÕÚÙÝ':     # the disc has it
                    on = unicodedata.normalize('NFC', b + rest[-1])
                else:
                    lines += _mark(tone, x, y, z, thick)
                    if b == 'i':
                        first = 8 if key == 'std' else 13
                        lines += [] if key == 'std' else MARKS['sub']['ı'][3]
            if '\u031b' in rest:
                hx, hy = HORN[key][b]
                hy += down
                lines += [(thick, [(hx, hy), (hx + 1.3 * z, hy - 0.8 * z), (hx + 1.7 * z, hy - 2.0 * z)])]
            out[u] = (on, first, down, lines)
    return out


def _more_marks(key):
    """Hungarian's double acutes, Romanian's commas under s and t, Slovak's l and r, Croatian's c."""
    P, M, out = PLACE[key], dict(MIDDLE[key], **({'l': 6.6, 'L': 5.6, 't': 7.4, 's': 8.0, 'S': 8.6} if key == 'std' else
                                                 {'l': 12.2, 'L': 11.0, 't': 12.6, 's': 13.4, 'S': 14.2})), {}
    z, thick, std = P['size'], P['thick'], key == 'std'
    for u in 'őűŐŰ':
        b = unicodedata.normalize('NFD', u)[0]
        y = P['high'] if b.isupper() else P['low']
        out[u] = (b, 0, 0, [l for dx in (-1.6, 1.7) for l in [(thick * 0.92, [(M[b] + dx * z - 0.7 * z, y + 1.0 * z), (M[b] + dx * z + 0.8 * z, y - 0.8 * z)])]])
    for u in 'ćĆŕŔĺĹ':
        b = unicodedata.normalize('NFD', u)[0]
        out[u] = (b, 0, 0, _mark('acute', M[b], (P['high'] - (0.5 if b == 'l' else 0)) if b.isupper() or b == 'l' else P['low'], z, thick))
    for u, b in (('ș', 's'), ('Ș', 'S'), ('ț', 't'), ('Ț', 'T')):
        x, y = M[b], 18.2 if std else 25.6
        out[u] = (b, 0, -2 if std else -3, [(thick, [(x + 0.3 * z, y - 0.3 * z), (x + 0.2 * z, y + 0.2 * z), (x - 0.6 * z, y + 1.0 * z)])])
    for u, b, x, y in (('ľ', 'l', 9.6, 5.0), ('Ľ', 'L', 11.0, 5.0)) if std else (('ľ', 'l', 16.6, 8.8), ('Ľ', 'L', 18.0, 8.8)):
        out[u] = (b, 0, 0, [(thick, [(x, y), (x - 0.1 * z, y + 0.8 * z), (x - 0.8 * z, y + 2.2 * z)])])
    return out


for _key in MARKS:
    MARKS[_key].update(_vietnamese_marks(_key))
    MARKS[_key].update(_czech_marks(_key))
    MARKS[_key].update(_more_marks(_key))


def mark_view(key, unit, cw, ch, S=SCALE):
    """A mark's picture, its light alone, S times as big."""
    im = Image.new('L', (cw * S, ch * S), 0)
    d = ImageDraw.Draw(im)
    for w, pts in MARKS[key][unit][3]:
        r = w * S / 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * S))
            for i in range(n + 1):
                x, y = (x0 + (x1 - x0) * i / n) * S, (y0 + (y1 - y0) * i / n) * S
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return im


def mark_cell(key, unit, cw, ch, outlined, S=SCALE):
    view = mark_view(key, unit, cw, ch)
    small = lambda im: im.resize((cw, ch), Image.BOX)
    return small(view), small(view.filter(ImageFilter.MaxFilter(2 * int(2.1 * S) + 1))) if outlined else small(view)


def make_letters(lang, units, out, us):
    """letters.json and the two .letters files; returns {'std': {unit: width}, 'sub': ...}."""
    L = LANGS[lang]
    marks = L.get('marks')
    two = L.get('two_byte', False)
    if two:
        # (none ending in 0xA5: the game draws the Y button for it)
        free = (hi << 8 | lo for hi in range(0x81, 0xA0) for lo in range(0x80, 0xFD) if lo != 0xA5)
    else:
        free = iter([c for c in range(0x80, 0x100) if c != 0xA5])   # (0xA5: the Y button)
    allu = sorted(set(units['std']) | set(units['sub']))
    if marks:
        allu = [u for u in allu if u in marks]
    codes = {u: marks[u] if marks else next(free) for u in allu}
    widths = {}
    for name, key, cw, ch, outlined in (('standard', 'std', 20, 20, False), ('demo', 'sub', 30, 30, True)):
        if not marks:
            size, base = L[key]
            face = ImageFont.truetype(os.path.join(HERE, 'fonts', L['font'] + '.ttf'), round(size * SCALE), layout_engine=ImageFont.Layout.RAQM)
        want = allu if not two or key == 'std' else sorted(units['sub'])
        body = struct.pack('>4sHHHH', b'SMSL', cw, ch, 2 if outlined else 0, len(want))
        widths[key] = {}
        for u in want:
            if marks:
                kern, w = us[key].width(MARKS[key][u][0].encode('cp1252')[0])
                I, A = mark_cell(key, u, cw, ch, outlined)
            else:
                kern, w, I, A = cell_of(lang, u, face, base, cw, ch, outlined)
            i = I.tobytes()
            if outlined:
                a = A.tobytes()
                cell = bytes(round(max(p, q) / 17) << 4 | round(p / 17) for p, q in zip(i, a))
            else:
                cell = bytes(round(i[k] / 17) << 4 | round(i[k + 1] / 17) for k in range(0, len(i), 2))
            body += struct.pack('>HBB', codes[u], kern, w) + cell
            widths[key][u] = w
        with open(os.path.join(out, name + '.letters'), 'wb') as f:
            f.write(body)
    with open(os.path.join(out, 'letters.json'), 'w', encoding='utf-8') as f:
        d = {'two_byte': two, 'codes': codes}
        if marks:
            d['on'] = {n: {u: list(MARKS[k][u][:3]) for u in allu} for n, k in (('standard', 'std'), ('demo', 'sub'))}
        json.dump(d, f, ensure_ascii=False, indent=0)
        f.write('\n')
    return widths


# ---- lines -----------------------------------------------------------------------------------------------

TAG = re.compile(r'(\{[^}]*\})')
ICONS = {'A': '@', 'B': '#', 'X': '+', 'Y': '\xa5', 'Z': '$', 'L': '<', 'R': '>', 'C': '%', 'left': '{', 'right': '}',
         'left2': '[', 'right2': ']'}
CHOICE = re.compile(r'\{choice\d:[^}]*\}')
LIMIT = {'balloon': 170, 'scene': 263, 'save': 392, 'load': 352, 'guide': 244, 'subtitle': 670}


class Fit:
    def __init__(self, lang, us, widths):
        self.lang, self.us, self.w = lang, us, widths
        self.cache = {}
        self.tight = False

    def width(self, s, key='std'):
        got = self.cache.get((key, s))
        if got is None:
            got = 0
            for p in TAG.split(s):
                if p.startswith('{'):
                    n = p[1:-1]
                    got += self.us[key].width(ord(ICONS[n]))[1] if n in ICONS else 30 if n.startswith('value') else 0
                    continue
                for u in letters_in(self.lang, shape(self.lang, p)):
                    w = self.w[key].get(u) if self.w else None
                    got += w if w is not None else self.us[key].width(u.encode('cp1252')[0])[1]
            self.cache[(key, s)] = got
        return got

    def join(self, a, b):
        """Two pieces of a line put together: with a space, but not between Japanese letters."""
        if not a or not b:
            return a + b
        x, y = TAG.sub('', a)[-1:], TAG.sub('', b)[:1]
        return a + ('' if self.lang in NO_SPACES and not (x.isascii() and y.isascii() and x and y) else ' ') + b

    def wrap_ja(self, text, limit, key):
        """Japanese and Chinese have no spaces: broken between phrases (budoux; jieba's words); between letters if a phrase is too long for a line, or
        everywhere when tight. Never before a small letter or closing mark, after an opening one, or in a Latin word."""
        places, plain = [], ''                       # each letter: what is before it that draws nothing, and itself
        lead = ''
        for p in TAG.split(text):
            if p.startswith('{') and p[1:-1] not in ICONS and not p.startswith('{value'):
                lead += p
            elif p.startswith('{'):
                places.append((lead, p)); plain += 'A'; lead = ''
            else:
                for c in p:
                    places.append((lead, c)); plain += c; lead = ''
        if not places:
            return [text]
        loose, k = set(), 0
        for w in {'ja': japanese_phrases, 'zh': chinese_words, 'th': thai_words}[self.lang](plain):
            k += len(w)
            loose.add(k)
        def may(i):
            a, b = plain[i - 1], plain[i]
            if a == ' ' or b == ' ':
                return True
            if self.lang == 'th':                    # (only between words)
                return i in loose and not ('\u0e2f' <= b <= '\u0e3a' or '\u0e45' <= b <= '\u0e4e' or b in '”.,!?)"\'' or '\u0e40' <= a <= '\u0e44'
                                           or a in '“("' or (a.isascii() and b.isascii()) or a == b == '.')
            return not (b in NOT_FIRST or a in NOT_LAST or (a.isascii() and b.isascii()) or (a == b and a in '…—'))
        ends = [i for i in range(1, len(plain)) if may(i)]
        phrase = [i for i in ends if i in loose or plain[i - 1] in '。！？…、 \u3000']
        # a tag that closes stays with what is before it
        def cut(a, b):
            s = ''.join(l + c for l, c in places[a:b])
            m = re.match(r'(?:\{(?:color|speed):0\})+', s) if a else None
            return (m.group(0) if m else ''), s[m.end() if m else 0:]
        lines, at = [], 0
        while at < len(places):
            best = None
            for kind in ((ends,) if self.tight else (phrase, ends)):
                for i in [e for e in kind if e > at] + [len(places)]:
                    if self.width(cut(at, i)[1].strip(' \u3000'), key) <= limit:
                        best = i
                    else:
                        break
                if best:
                    break
            best = best or min([e for e in ends if e > at] + [len(places)])
            closing, s = cut(at, best)
            if closing and lines:
                lines[-1] += closing
            lines.append(s.strip(' \u3000'))
            at = best
        lines[-1] += lead
        return lines

    def wrap(self, text, limit, key='std'):
        if self.lang in NO_SPACES or self.lang == 'th':
            return self.wrap_ja(text, limit, key)
        lines, cur = [], ''
        for w in text.split(' '):
            if not w:
                continue
            t = cur + ' ' + w if cur else w
            if self.width(t, key) <= limit or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        return lines + [cur] if cur or not lines else lines

    def pages(self, par, limit, page=3):
        """Lines of 3 a page, a sentence kept on one page when it fits."""
        parts = [s.strip() for s in re.findall(r'.+?(?:[.!?؟।]+(?:\{[^}]*\})*["\')]*(?:\{[^}]*\})*(?=\s|$)|$)', par) if s.strip()]
        if self.lang in NO_SPACES:
            parts = [s.strip() for s in re.findall(r'.+?(?:[。！？!?…]+(?:\{[^}]*\})*[」』）”’]*(?:\{(?:color|speed):0\})*|$)', par) if s.strip()]
        if self.lang == 'th':                        # its spaces are between phrases
            parts = CHOICE.sub('', par).split()
        lines, cur = [], ''
        for s in parts:
            both = self.join(cur, s)
            if len(self.wrap(both, limit)) <= page:
                cur = both
                continue
            if cur:
                lines += self.wrap(cur, limit)
                lines += [''] * (-len(lines) % page)
            w = self.wrap(s, limit)
            full = len(w) - (len(w) % page or page)
            lines += w[:full]
            cur = ''
            for x in w[full:]:
                cur = cur + x if self.lang == 'th' else self.join(cur, x)
        return lines + (self.wrap(cur, limit) if cur else [])


NOT_FIRST = set('”’；》—·、。，．・：；！？…ー〜」』）々ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ,.!?)')
NOT_LAST = set('「『（(“‘《')
_phrases = None


def japanese_phrases(text):
    global _phrases
    if _phrases is None:
        import budoux
        _phrases = budoux.load_default_japanese_parser()
    return _phrases.parse(text)


def chinese_words(text):
    import jieba
    jieba.setLogLevel(60)
    return jieba.lcut(text)


def thai_words(text):
    from pythainlp.tokenize import word_tokenize
    return word_tokenize(text, engine='newmm')


_shaper = None


def shape(lang, s):
    """Arabic letters in the forms they join in."""
    global _shaper
    if lang in SIGNS:
        return signs_put(lang, s)
    if lang not in RTL:
        return s
    if _shaper is None:
        import arabic_reshaper
        _shaper = arabic_reshaper.ArabicReshaper({'delete_harakat': True, 'delete_tatweel': False, 'support_ligatures': True,
                                                  'RIAL SIGN': False, 'ARABIC LIGATURE ALLAH': False,
                                                  'ARABIC LIGATURE LAM WITH ALEF': True, 'ARABIC LIGATURE LAM WITH ALEF WITH HAMZA ABOVE': True,
                                                  'ARABIC LIGATURE LAM WITH ALEF WITH HAMZA BELOW': True,
                                                  'ARABIC LIGATURE LAM WITH ALEF WITH MADDA ABOVE': True})
    return _shaper.reshape(s).replace(ZWNJ, '')


ZWNJ = '\u200c'                             # Persian: the letters beside it not joined


LTR = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9 .,:\'/&_+!*-]*[A-Za-z0-9])?')
MIRROR = {'(': ')', ')': '('}


def visual(line, state):
    """An Arabic line as it is drawn, left to right: its letters joined and turned round, numbers and Latin words
    kept; the colour and speed each letter has set again where they change (state: at the line's start; updated)."""
    # pieces: [character or icon, (colour, speed)], tags with no place of their own first
    items, lead = [], ''
    choices = ''.join('{choice%s:%s}' % (c[7], shape('ar', c[9:-1])[::-1]) for c in CHOICE.findall(line))
    for p in TAG.split(CHOICE.sub('', line)):
        if not p.startswith('{'):
            items += [[c, tuple(state)] for c in p]
            continue
        n, _, arg = p[1:-1].partition(':')
        if n == 'color':
            state[0] = int(arg)
        elif n == 'speed':
            state[1] = int(arg)
        elif n in ICONS or n == 'value':
            items.append([p, tuple(state)])
        else:
            lead += p
    # joined forms, letter by letter (a lam-alef takes its lam's colour)
    text = ''.join(c if len(c) == 1 else '\x00' for c, _ in items)
    text = re.sub('[\u064B-\u0652]', '\x01', text)
    items = [it for it, c in zip(items, text) if c != '\x01']
    text = text.replace('\x01', '')
    joined, k, out = shape('ar', text), 0, []
    items = [it for it in items if it[0] != ZWNJ]
    for c in joined:
        out.append([items[k][0] if c == '\x00' else c, items[k][1]])
        k += 2 if len(unicodedata.decomposition(c).split()) == 3 else 1     # (a lam-alef is two letters)
    assert k == len(items), (line, joined, k, len(items))
    # turned round, but for the left-to-right runs
    flat = ''.join(c if len(c) == 1 else '\x00' for c, _ in out)
    runs, pos = [], 0
    for m in LTR.finditer(flat):
        runs += [[x] for x in out[pos:m.start()]] + [out[m.start():m.end()]]
        pos = m.end()
    runs += [[x] for x in out[pos:]]
    res, was = lead, tuple(visual.at)
    for r in reversed(runs):
        for c, st in r:
            if st[0] != was[0]:
                res += '{color:%d}' % st[0]
            if st[1] != was[1]:
                res += '{speed:%d}' % st[1]
            was = st
            res += MIRROR.get(c, c) if len(r) == 1 else c
    visual.at = was
    return res + choices


def arabic(text, fit, pad):
    """visual() over a message's lines; pad: each page's lines set to the right, by spaces."""
    state = [0, 0]
    visual.at = (0, 0)
    lines = text.split('\n')
    space = fit.width(' ')
    wide = max((fit.width(l) for l in lines), default=0)
    out = []
    for l in lines:
        v = visual(l, state)
        if pad and v and len(lines) > 1:
            v = ' ' * max(0, int((wide - fit.width(l)) // space)) + v
        out.append(v)
    if visual.at != tuple(state):
        out[-1] += '{color:%d}' % state[0] if visual.at[0] != state[0] else ''
        out[-1] += '{speed:%d}' % state[1] if visual.at[1] != state[1] else ''
    return '\n'.join(out)


def kind_of(refs):
    r = ' '.join(f for f, _ in refs)
    for k, words in (('balloon', ('balloon',)), ('subtitle', ('subtitle',)), ('scene', ('scene/', 'sys_message')), ('info', ('infomess',)),
                     ('save', ('savemessage',)), ('load', ('loadmessage',)), ('guide', ('guidemess',))):
        if any(w in r for w in words):
            return k
    return 'name'


def norm(s):
    return '⏎⏎'.join(re.sub(r'\s*\n\s*', ' ', p).strip() for p in re.split(r'\n{2,}', s.strip('\n')))


def fitted(en, t, refs, fit, problems, i):
    """A translated message laid out for where it is shown."""
    kind = kind_of(refs)
    lead, trail = len(en) - len(en.lstrip('\n')), len(en) - len(en.rstrip('\n'))
    core, choice = en.strip('\n'), ''.join(CHOICE.findall(t))
    n = core.count('\n') + 1
    t = CHOICE.sub('', t)
    pars = [p.strip() for p in t.split('⏎⏎') if p.strip()]
    key = 'sub' if kind == 'subtitle' else 'std'
    if kind == 'scene':
        lines = []
        for k, p in enumerate(pars):
            got = fit.pages(p, LIMIT['scene'])
            if k == 0 and choice:
                got[0] += choice
            if k < len(pars) - 1:
                got += [''] * (-len(got) % 3)
            lines += got
    elif kind in ('info', 'name') or (n == 1 and kind in ('guide', 'save', 'load')):
        lines = [(' ' if fit.lang not in NO_SPACES else '').join(pars) + choice]
        lim = {'info': 1 << 30, 'name': 391}.get(kind, 392)
        if any('stagename' in f for f, _ in refs):
            lim = 274
        if fit.width(lines[0]) > lim:
            problems.append((i, kind, fit.width(lines[0]), lim, lines[0]))
    else:
        most = {'balloon': 6, 'subtitle': max(n, 2)}.get(kind, max(n, 5))
        for fit.tight in (False, True):
            lines = []
            for k, p in enumerate(pars):
                lines += ([''] if k else []) + fit.wrap(p, LIMIT[kind], key)
            if len(lines) <= most:
                break
        fit.tight = False
        if choice:
            lines[0] += choice
        if len(lines) > most or any(fit.width(l, key) > LIMIT[kind] for l in lines):
            problems.append((i, kind, len(lines), most, '⏎'.join(lines)))
    s = '\n'.join(lines)
    if fit.lang in SIGNS:
        s = ''.join(p if p.startswith('{') and not p.startswith('{choice') else p[:9] + signs_put(fit.lang, p[9:]) if p.startswith('{choice') else signs_put(fit.lang, p) for p in TAG.split(s))
    if fit.lang in RTL:
        s = arabic(s, fit, kind in ('scene', 'balloon'))
    return '\n' * lead + s + '\n' * trail


def source():
    """{'sunshine': [(english, refs, number or -1)], 'eclipse': ...}: the lines as the Swedish packs' text.po have them;
    a line's number is that of its words (line breaks aside) among all the lines worth translating, in order."""
    number, out = {}, {}
    for name, folder in (('sunshine', 'sv'), ('eclipse', 'sv-eclipse')):
        out[name] = []
        for en, _, refs in parse_po(os.path.join(ROOT, folder, 'text.po')):
            k = norm(en)
            bare = re.sub(r'\{[^}]*\}', '', k.replace('{choice', '{c'))
            if k not in number and (re.search('[A-Za-z]{2}', bare) or 'choice' in k):
                number[k] = len(number)
            out[name].append((en, refs, number.get(k, -1)))
    return out


def quote(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def main():
    us = {'std': Font(open(os.path.join(sys.argv[1], 'data/nintendo.szs/font/standard_fontex.bfn'), 'rb').read()),
          'sub': Font(open(os.path.join(sys.argv[1], 'data/subtitle.szs/font/demo_font.bfn'), 'rb').read())}
    where = source()
    for lang in sys.argv[2:] or LANGS:
        tr = {}
        for line in open(os.path.join(HERE, 'text', lang + '.txt'), encoding='utf-8'):
            k, _, t = line.rstrip('\n').partition('|')
            if t:
                tr[int(k)] = unicodedata.normalize('NFC', t)
        units = {'std': set(), 'sub': set()}
        for e in where['sunshine'] + where['eclipse']:
            if e[2] < 0:
                continue
            t = CHOICE.sub(lambda m: m.group(0)[1:-1].split(':', 1)[1], tr[e[2]])
            for p in TAG.split(t.replace('⏎', '')):
                if not p.startswith('{'):
                    k = 'sub' if kind_of([tuple(r) for r in e[1]]) == 'subtitle' else 'std'
                    units[k] |= {u for u in letters_in(lang, shape(lang, p)) if ord(u[0]) > 126 and LANGS[lang] and u in LANGS[lang].get('marks', [u])}
        units['std'] |= {u for u in letters_in(lang, EXTRA.get(lang, '')) if u != ' '}
        problems = []
        for pack, src in ((lang, 'sunshine'), (lang + '-eclipse', 'eclipse')):
            out = os.path.join(ROOT, pack)
            os.makedirs(out, exist_ok=True)
            widths = make_letters(lang, units, out, us) if LANGS[lang] else None
            fit = Fit(lang, us, widths)
            n = 0
            with open(os.path.join(out, 'text.po'), 'w', encoding='utf-8') as f:
                f.write('# %s in %s. Made by tools/world/make.py: change tools/world/text/%s.txt, not this file.\n'
                        '# Each msgid is the MD5 of the English line it translates.\nmsgid ""\nmsgstr ""\n'
                        '"Last-Translator: Allebale\\n"\n"Language: %s\\n"\n"Content-Type: text/plain; charset=UTF-8\\n"\n' %
                        ('Super Mario Sunshine' if src == 'sunshine' else 'Super Mario Eclipse', lang, lang, lang))
                for en, refs, k in where[src]:
                    refs = [tuple(r) for r in refs if not r[0].startswith(('title/', 'data/title.szs'))]
                    if k < 0 or not refs:
                        continue
                    s = fitted(en, tr[k], refs, fit, problems, k)
                    f.write('\n#: %s\nmsgid "md5:%s"\nmsgstr ""\n' % (' '.join('%s:%s' % r for r in refs), hashlib.md5(en.encode()).hexdigest()))
                    f.write('\n'.join(quote(x) for x in s.splitlines(True)) + '\n')
                    n += 1
            print('%s: %d lines, letters %d + %d' % (pack, n, len(units['std']), len(units['sub'])))
        seen = set()
        for p in problems:
            if p[0] not in seen:
                seen.add(p[0])
                print('  does not fit', lang, *p)


if __name__ == '__main__':
    main()
