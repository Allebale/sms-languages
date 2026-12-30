#!/usr/bin/env python3
"""Suomi, Íslenska, Bahasa Indonesia, Türkçe, Українська, Русский, 한국어, 日本語, 简体中文, हिन्दी, العربية, فارسی and Ελληνικά: text/<lang>.txt (one line a message of source.txt: its
number|the translation, ⏎⏎ between paragraphs) into <lang>/ and <lang>-eclipse/: text.po (its lines fitted to the
game's boxes by the letters' own widths) and, for the languages whose letters the game's fonts lack, their letters
(translation-kit/letters.py), drawn from the free fonts in fonts/ (OFL).

python3 make.py US_FONTS [lang ...]
US_FONTS: a folder with the disc's data/nintendo.szs/font/standard_fontex.bfn and data/subtitle.szs/font/demo_font.bfn
(for the plain letters' widths; nothing of them goes into the translations).
English lines are not in the .po files: each msgid is the MD5 of the line it translates."""
import hashlib, json, os, re, struct, sys, unicodedata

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
    'el': dict(font='greek-mplus-rounded-1c', std=(17.6, 17.6), sub=(23.6, 25.8)),
    'is': None,
    'id': None,
    'fa': dict(font='arabic-baloo-bhaijaan2', std=(17.0, 14.5), sub=(23.0, 20.5)),
    # the disc's own letters with marks on them (letters.py's "on"), in the places Windows-1254 has them
    'tr': dict(marks={'Ğ': 0xD0, 'İ': 0xDD, 'Ş': 0xDE, 'ğ': 0xF0, 'ı': 0xFD, 'ş': 0xFE}),
}
RTL = ('ar', 'fa')                          # Arabic letters
SCALE = 6
NO_SPACES = ('ja', 'zh')                    # written without spaces between words

# ---- letters ---------------------------------------------------------------------------------------------

HINDI = re.compile('(?:[\u0915-\u0939]\u093c?\u094d)*[\u0915-\u0939]\u093c?(?:\u094d|[\u093e-\u094c])?[\u0900-\u0903]*'
                   '|[\u0904-\u0914][\u0900-\u0903]*')
ZWJ = '\u200d'


def letters_in(lang, text):
    """The text cut into the pieces a letter picture is made of."""
    if lang == 'hi':
        out, pos = [], 0
        for m in HINDI.finditer(text):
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
    if y1 > hi or y0 < lo:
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
        for w in (japanese_phrases if self.lang == 'ja' else chinese_words)(plain):
            k += len(w)
            loose.add(k)
        def may(i):
            a, b = plain[i - 1], plain[i]
            if a == ' ' or b == ' ':
                return True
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
        if self.lang in NO_SPACES:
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
                cur = self.join(cur, x)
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


_shaper = None


def shape(lang, s):
    """Arabic letters in the forms they join in."""
    global _shaper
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
