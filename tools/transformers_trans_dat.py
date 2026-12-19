#!/usr/bin/env python3
"""transformers-nx (2026-12-19): reads TRANS.DAT, Traveller's Tales' archive of Transformers: The Game, and unpacks its
LZ2K-compressed files. Made to find the game's shaders: shaders/shaders.pak holds 420 compiled Xenos shaders
(the only file in the archive with any), which the game loads when a map first needs them.

The archive:
- The first word (little-endian), negated and shifted left 8, is the index's offset (0x76059D00 on the disc).
- The index: version -2, the file count, then per file {offset >> 8, stored size, size, type} (four u32 LE; type 2 =
  LZ2K-compressed, 134 files; type 0 = stored, 3,135).
- Then the name records: a count, then per record {i16 a, i16 b, u32 name offset}. Record 0 is the root. A record with
  a > 0 is a folder whose last child is record a; a record with a <= 0 is file number -a; b is the previous sibling
  (0: none). The names follow: a u32 length, then zero-ended strings.

LZ2K: chunks of "LZ2K", u32 unpacked size, u32 packed size, then the data. A chunk whose packed size equals its
unpacked size is stored as it is; every other chunk is Haruhiko Okumura's ar002 (the LHA -lh5- coder) with DICBIT 13:
NC 510, NT 19 (TBIT 5), NP 14 (PBIT 4), CBIT 9, bits read most significant first, a 16-bit block size before each
block's tables. All 134 compressed files unpack to the size the index gives.

  python tools/transformers_trans_dat.py list <TRANS.DAT>
  python tools/transformers_trans_dat.py extract <TRANS.DAT> <name, e.g. shaders/shaders.pak> <out file>

Then tools/transformers_shader_scan.py --data <out file> dumps the shaders. What this writes is game data: keep it in
out/ (ignored by git), never commit or share it. This tool is slow (Python, bit by bit): about a minute for shaders.pak.
"""
import struct
import sys


def read_index(path):
    f = open(path, 'rb')
    (word,) = struct.unpack('<I', f.read(4))
    at = ((-word) & 0xFFFFFFFF) << 8
    f.seek(at)
    head = f.read(8)
    version, count = struct.unpack('<iI', head)
    if version != -2:
        sys.exit(f'transformers_trans_dat: index version {version}, not -2')
    rest = f.read(count * 16 + 4)
    files = [struct.unpack_from('<IIII', rest, i * 16) for i in range(count)]
    (nrec,) = struct.unpack_from('<I', rest, count * 16)
    recs_raw = f.read(nrec * 8 + 4)
    recs = [struct.unpack_from('<hhI', recs_raw, i * 8) for i in range(nrec)]
    (pool_len,) = struct.unpack_from('<I', recs_raw, nrec * 8)
    pool = f.read(pool_len)

    def name(o):
        return pool[o:pool.index(b'\0', o)].decode('latin1')

    parent = {}
    for i, (a, _b, _o) in enumerate(recs):
        if a > 0 or i == 0:
            c, seen = a, set()
            while c > 0 and c not in seen:  # the folder's last child, then each previous sibling
                seen.add(c)
                parent[c] = i
                c = recs[c][1]

    def path(i):
        parts = []
        while i:
            parts.append(name(recs[i][2]))
            i = parent.get(i, 0)
        return '/'.join(reversed(parts))

    names = {-a: path(i) for i, (a, _b, _o) in enumerate(recs) if i and a <= 0}
    return f, files, names


class Bits:
    def __init__(self, data):
        self.d, self.pos = data, 0

    def peek(self, n):
        v, p = 0, self.pos
        for _ in range(n):
            b = p >> 3
            v = v << 1 | ((self.d[b] >> (7 - (p & 7))) & 1 if b < len(self.d) else 0)
            p += 1
        return v

    def get(self, n):
        v = self.peek(n)
        self.pos += n
        return v


def canonical(lens):
    """ar002's make_table order: codes by length, then by symbol"""
    codes, code = {}, 0
    top = max(lens)
    for length in range(1, top + 1):
        for sym, l in enumerate(lens):
            if l == length:
                codes[(length, code)] = sym
                code += 1
        code <<= 1
    return codes, top


def decode(bits, table):
    codes, top = table
    if codes is None:
        return top
    code = 0
    for length in range(1, top + 1):
        code = code << 1 | bits.get(1)
        sym = codes.get((length, code))
        if sym is not None:
            return sym
    raise ValueError('LZ2K: a code no table has')


def read_pt_len(bits, nn, nbit, special):
    n = bits.get(nbit)
    if n == 0:
        return (None, bits.get(nbit))
    lens = []
    while len(lens) < n:
        c = bits.get(3)
        if c == 7:
            while bits.get(1):
                c += 1
        lens.append(c)
        if len(lens) == special:
            lens += [0] * bits.get(2)
    return canonical(lens + [0] * (nn - len(lens)))


def read_c_len(bits, pt):
    n = bits.get(9)
    if n == 0:
        return (None, bits.get(9))
    lens = []
    while len(lens) < n:
        c = decode(bits, pt)
        if c <= 2:
            lens += [0] * (1 if c == 0 else bits.get(4) + 3 if c == 1 else bits.get(9) + 20)
        else:
            lens.append(c - 2)
    return canonical(lens + [0] * (510 - len(lens)))


def unpack_chunk(data, size):
    bits, out, left = Bits(data), bytearray(), 0
    while len(out) < size:
        if left == 0:
            left = bits.get(16)
            pt = read_pt_len(bits, 19, 5, 3)
            ct = read_c_len(bits, pt)
            pp = read_pt_len(bits, 14, 4, -1)
        left -= 1
        c = decode(bits, ct)
        if c < 256:
            out.append(c)
            continue
        length = c - 253
        dist = decode(bits, pp)
        if dist:
            dist = (1 << (dist - 1)) + bits.get(dist - 1)
        src = len(out) - dist - 1
        if src < 0:
            raise ValueError('LZ2K: a distance before the chunk')
        for i in range(length):
            out.append(out[src + i])
    return bytes(out[:size])


def unpack(data, size):
    out, at = bytearray(), 0
    while at + 12 <= len(data) and len(out) < size:
        if data[at:at + 4] != b'LZ2K':
            raise ValueError(f'LZ2K: no chunk at {at}')
        us, cs = struct.unpack_from('<II', data, at + 4)
        block = data[at + 12:at + 12 + cs]
        out += block if cs == us else unpack_chunk(block, us)
        at += 12 + cs
    if len(out) != size:
        raise ValueError(f'LZ2K: {len(out)} bytes, the index says {size}')
    return bytes(out)


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('list', 'extract'):
        sys.exit(__doc__)
    f, files, names = read_index(sys.argv[2])
    if sys.argv[1] == 'list':
        for i, (off, stored, size, kind) in enumerate(files):
            print(f'{i:5} {off << 8:#012x} {stored:10} {size:10} {"lz2k" if kind == 2 else "stored":6} {names.get(i, "?")}')
        return
    want = sys.argv[3].replace('\\', '/').lower()
    hits = [i for i, n in names.items() if n.lower() == want]
    if not hits:
        sys.exit(f'transformers_trans_dat: no file {sys.argv[3]}')
    off, stored, size, kind = files[hits[0]]
    f.seek(off << 8)
    data = f.read(stored)
    data = unpack(data, size) if kind == 2 else data[:size]
    open(sys.argv[4], 'wb').write(data)
    print(f'transformers_trans_dat: {names[hits[0]]}: {len(data):,} bytes to {sys.argv[4]}')


if __name__ == '__main__':
    main()
