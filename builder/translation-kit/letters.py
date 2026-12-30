"""A translation whose letters are not in the game's fonts at all (Cyrillic, Arabic, Korean, Devanagari) brings
its own, drawn from free fonts: letters.json in its folder ({"two_byte": false, "codes": {letter: code}}) and
their pictures, standard.letters and demo.letters (the text font's cells of 20 by 20, 4 bits a pixel, and the
subtitles' 30 by 30, 8 bits: alpha and light).

One-byte letters go into the disc's fonts in place of the accented letters the language has no use for. More
letters than fit there (Korean, Hindi) make the fonts two-byte ones, as the Japanese game's are (Shift-JIS's lead
bytes): the disc's own plain letters and button pictures, and the translation's letters after them.

A letter that is one of the disc's with a mark (Turkish: g and a breve) can be made from the disc's own: "on" in
letters.json, {"standard": {letter: [the disc's letter, the first row of it kept, rows moved down]}, "demo": ...};
its picture then holds the mark alone. Nothing here needs Pillow."""
import json
import os
import re
import struct


class Letters:
    def __init__(self, folder):
        with open(os.path.join(folder, 'letters.json'), encoding='utf-8') as f:
            d = json.load(f)
        self.two_byte = bool(d.get('two_byte'))
        self.codes = d['codes']
        self.on = d.get('on', {})
        self.folder = folder
        # (the longest first: a Hindi syllable is one letter here)
        self.split = re.compile('|'.join(re.escape(k) for k in sorted(self.codes, key=len, reverse=True)) + r'|.', re.S)

    def __contains__(self, ch):
        return ch in self.codes

    def encode(self, text):
        out = bytearray()
        for ch in self.split.findall(text):
            code = self.codes.get(ch)
            if code is None:
                out += ch.encode('ascii' if self.two_byte else 'cp1252')
            elif code > 0xFF:
                out += bytes([code >> 8, code & 0xFF])
            else:
                out.append(code)
        return bytes(out)

    def pictures(self, which):
        """{code: (kerning, width, cell bytes)} of standard.letters or demo.letters, and the cells' size."""
        with open(os.path.join(self.folder, which + '.letters'), 'rb') as f:
            d = f.read()
        magic, cw, ch, fmt, n = struct.unpack('>4sHHHH', d[:12])
        if magic != b'SMSL':
            raise ValueError(which + '.letters is not a letters file')
        size = cw * ch // 2 if fmt == 0 else cw * ch
        out, o = {}, 12
        for _ in range(n):
            code, kern, width = struct.unpack('>HBB', d[o:o + 4])
            out[code] = (kern, width, d[o + 4:o + 4 + size])
            o += 4 + size
        return cw, ch, fmt, out

    def font(self, disc_font, which):
        """The disc's font (a bfn.Font) with these letters, as the bytes of a .bfn."""
        cw, ch, fmt, cells = self.pictures(which)
        if (cw, ch, fmt) != (disc_font.cw, disc_font.ch, disc_font.fmt):
            raise ValueError('the %s font is not laid out as expected' % which)
        if self.two_byte:
            return two_byte_font(disc_font, cells)
        for u, (base, first, down) in self.on.get(which, {}).items():      # (all read before any is written)
            base = base.encode('cp1252')[0]
            cells[self.codes[u]] = tuple(disc_font.width(base)) + (
                marked(read_cell(disc_font, base), cells[self.codes[u]][2], cw, ch, fmt, first, down),)
        for code, (kern, width, cell) in cells.items():
            write_cell(disc_font.d, lambda x, y, g=disc_font.index(code): disc_font._px(g, x, y), cell, cw, ch, fmt)
            disc_font.set_width(code, kern, width)
        return bytes(disc_font.d)


def marked(cell, mark, cw, ch, fmt, first, down):
    """The disc's letter from its row `first` on, moved `down` rows, with the mark's picture on it: the lighter of the
    two, for each of a byte's halves (two dots, or a dot's alpha and light)."""
    row = cw // 2 if fmt == 0 else cw
    kept = bytes(first * row) + cell[first * row:]
    kept = bytes(down * row) + kept[:len(kept) - down * row] if down >= 0 else kept[-down * row:] + bytes(-down * row)
    return bytes(max(a & 0xF0, b & 0xF0) | max(a & 15, b & 15) for a, b in zip(kept, mark))


def write_cell(out, where, cell, cw, ch, fmt):
    for y in range(ch):
        for x in range(cw):
            o, half = where(x, y)
            k = y * cw + x
            if fmt == 0:
                v = cell[k // 2] >> 4 if k % 2 == 0 else cell[k // 2] & 15
                out[o] = (out[o] & 0x0F) | (v << 4) if half == 0 else (out[o] & 0xF0) | v
            else:
                out[o] = cell[k]


def read_cell(font, code):
    """A glyph's cell as Letters.pictures has them."""
    g, out = font.index(code), bytearray(font.cw * font.ch // (2 if font.fmt == 0 else 1))
    for y in range(font.ch):
        for x in range(font.cw):
            o, half = font._px(g, x, y)
            k = y * font.cw + x
            if font.fmt == 0:
                v = (font.d[o] >> 4) if half == 0 else font.d[o] & 15
                out[k // 2] |= v << 4 if k % 2 == 0 else v
            else:
                out[k] = font.d[o]
    return bytes(out)


SHEET = 256     # the pictures' width and height


def two_byte_font(font, cells):
    cw, ch, fmt = font.cw, font.ch, font.fmt
    # the disc's own letters under 0x80, and the Y button (0xA5)
    glyphs = [(c,) + font.width(c) + (read_cell(font, c),) for c in list(range(32, 127)) + [0xA5]]
    glyphs += [(c,) + cells[c] for c in sorted(cells)]
    across, down = SHEET // cw, SHEET // ch
    size = SHEET * SHEET // (2 if fmt == 0 else 1)
    sheets = -(-len(glyphs) // (across * down))
    data = bytearray(size * sheets)

    def where(g):
        sheet, k = divmod(g, across * down)
        r, c = divmod(k, across)

        def px(x, y):
            X, Y = c * cw + x, r * ch + y
            if fmt == 0:
                p = (Y % 8) * 8 + X % 8
                return sheet * size + ((Y // 8) * (SHEET // 8) + X // 8) * 32 + p // 2, p % 2
            return sheet * size + ((Y // 4) * (SHEET // 8) + X // 8) * 32 + (Y % 4) * 8 + X % 8, None
        return px
    for g, (_, _, _, cell) in enumerate(glyphs):
        write_cell(data, where(g), cell, cw, ch, fmt)

    def block(tag, body):
        body += bytes(-(len(body) + 8) % 32)
        return tag + struct.pack('>I', len(body) + 8) + body
    index = {c: g for g, (c, _, _, _) in enumerate(glyphs)}
    from bfn import blocks
    old = bytes(font.d)
    io, _ = blocks(old)[b'INF1']
    asc, desc, width, leading = struct.unpack('>4H', old[io + 10:io + 18])
    parts = [block(b'INF1', struct.pack('>6H', 2, asc, desc, width, leading, index[ord('?')])),
             block(b'WID1', struct.pack('>HH', 0, len(glyphs) - 1) + b''.join(bytes([k, w]) for _, k, w, _ in glyphs))]
    for part in ([c for c in index if c < 0x100], [c for c in index if c >= 0x100]):
        if part:
            part.sort()
            parts.append(block(b'MAP1', struct.pack('>4H', 3, part[0], part[-1], len(part))
                               + b''.join(struct.pack('>HH', c, index[c]) for c in part)))
    parts.append(block(b'GLY1', struct.pack('>4HI5H', 0, len(glyphs) - 1, cw, ch, size, fmt, across, down, SHEET, SHEET)
                       + bytes(2) + bytes(data)))
    body = b''.join(parts)
    return b'FONTbfn1' + struct.pack('>II', len(body) + 32, len(parts)) + bytes(16) + body


def letters_of(folder):
    """The Letters of a translation's folder, or None."""
    return Letters(folder) if os.path.exists(os.path.join(folder, 'letters.json')) else None
