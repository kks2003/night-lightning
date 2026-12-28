#!/usr/bin/env python3
"""ZX7 compressor (Einar Saukas' format, optimal parse) and decompressor.

usage: zx7.py IN OUT        compress
       zx7.py -d IN OUT     decompress (to check)

Format: the first byte is a literal; then a bit stream, packed MSB first
into bytes that sit in the output where their first bit is written, mixed
with the literal and offset bytes.  Bit 0: a literal byte follows.  Bit 1:
a match: length - 1 in Elias gamma, then offset - 1: below 128 one byte,
else a byte with b7 set (the low 7 bits) and 4 more bits.  The end: bit 1
and an Elias gamma code of 16 zeros and a one.  Unpacked by dzx7_standard
(zx7.inc)."""
import sys

MAX_OFFSET = 2176
MAX_LEN = 65536


def elias_bits(v):
    return 2 * (v.bit_length() - 1) + 1


def compress(data):
    n = len(data)
    if n == 0:
        raise ValueError("empty input")
    INF = float("inf")
    # cost[i]: bits to encode data[i:] ; choice[i]: (length, offset) or (1, 0) literal
    cost = [INF] * (n + 1)
    choice = [None] * (n + 1)
    cost[n] = 0
    # previous positions of each byte pair
    pos = {}
    chains = [[] for _ in range(n)]
    for i in range(n - 1):
        key = data[i] << 8 | data[i + 1]
        chains[i] = pos.get(key, [])[-64:]      # a bounded search window
        pos.setdefault(key, []).append(i)
    for i in range(n - 1, 0, -1):
        best = 9 + cost[i + 1]
        bc = (1, 0)
        # the longest match for each kind of offset (short: 1-128, long: 129-2176)
        lens = {}
        for j in reversed(chains[i] if i < n - 1 else []):
            off = i - j
            if off > MAX_OFFSET:
                break
            m = 2
            while i + m < n and m < MAX_LEN and data[j + m] == data[i + m]:
                m += 1
            kind = 8 if off <= 128 else 12
            if m > lens.get(kind, (0, 0))[0]:
                lens[kind] = (m, off)
        for kind, (m, off) in lens.items():
            for L in range(2, m + 1):
                c = 1 + elias_bits(L - 1) + kind + cost[i + L]
                if c < best:
                    best, bc = c, (L, off)
        cost[i], choice[i] = best, bc
    # emit
    out = bytearray([data[0]])
    state = {"mask": 0, "index": 0}

    def bit(v):
        if state["mask"] == 0:
            state["mask"] = 128
            state["index"] = len(out)
            out.append(0)
        if v:
            out[state["index"]] |= state["mask"]
        state["mask"] >>= 1

    def gamma(v):
        i = 2
        while i <= v:
            bit(0)
            i <<= 1
        i >>= 1
        while i > 0:
            bit(v & i)
            i >>= 1

    i = 1
    while i < n:
        L, off = choice[i]
        if off == 0:
            bit(0)
            out.append(data[i])
            i += 1
        else:
            bit(1)
            gamma(L - 1)
            o = off - 1
            if o < 128:
                out.append(o)
            else:
                o -= 128
                out.append((o & 127) | 128)
                mask = 1024
                while mask > 127:
                    bit(o & mask)
                    mask >>= 1
            i += L
    bit(1)
    for _ in range(16):
        bit(0)
    bit(1)
    return bytes(out)


def decompress(src):
    """the reference decoder, written after dzx7_standard"""
    out = bytearray([src[0]])
    p = 1
    a, mask = 0, 0

    def bit():
        nonlocal a, mask, p
        if mask == 0:
            a, mask = src[p], 128
            p += 1
        b = 1 if a & mask else 0
        mask >>= 1
        return b

    while True:
        if not bit():
            out.append(src[p])
            p += 1
            continue
        z = 0
        while not bit():
            z += 1
        if z >= 16:
            return bytes(out)
        v = 1
        for _ in range(z):
            v = v << 1 | bit()
        L = v + 1
        e = src[p]
        p += 1
        if e & 128:
            hi = 0
            for _ in range(4):
                hi = hi << 1 | bit()
            o = (hi << 7 | (e & 127)) + 128
        else:
            o = e
        start = len(out) - (o + 1)
        for k in range(L):
            out.append(out[start + k])


def main():
    if sys.argv[1] == "-d":
        open(sys.argv[3], "wb").write(decompress(open(sys.argv[2], "rb").read()))
        return
    data = open(sys.argv[1], "rb").read()
    packed = compress(data)
    assert decompress(packed) == data, "round trip failed"
    open(sys.argv[2], "wb").write(packed)
    print("%s: %d -> %d bytes" % (sys.argv[1], len(data), len(packed)))


if __name__ == "__main__":
    main()
