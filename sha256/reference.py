#!/usr/bin/env python3
# reference.py - the reference computation behind the SHA-256 series.
#
# It holds a small SHA-256 (round, message schedule, one block) written
# from the definitions, checks it against Python's hashlib, writes the
# input streams the runs of the series read, and checks that the
# EXPECTED-FIELDS lines in the headers of parts 05, 07 and 08 equal
# this computation.
#
#   python3 sha256/reference.py --write    writes sha256/*.in
#   python3 sha256/reference.py --check    checks streams and headers
#
# The round constants K and the start words IV are computed from the
# primes (cube roots and square roots, integer arithmetic), not copied.
import hashlib, os, re, sys

MASK = 0xFFFFFFFF
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def iroot(n, k):
    lo, hi = 0, 1 << (n.bit_length() // k + 2)
    while lo < hi:
        m = (lo + hi + 1) // 2
        if m ** k <= n:
            lo = m
        else:
            hi = m - 1
    return lo


def primes(n):
    found, x = [], 2
    while len(found) < n:
        if all(x % p for p in found if p * p <= x):
            found.append(x)
        x += 1
    return found


K = [iroot(p << 96, 3) & MASK for p in primes(64)]
IV = [iroot(p << 64, 2) & MASK for p in primes(8)]
NAMES = "abcdefgh"


def rotr(x, n): return ((x >> n) | (x << (32 - n))) & MASK
def big_s0(a): return rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
def big_s1(e): return rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
def small_s0(x): return rotr(x, 7) ^ rotr(x, 18) ^ (x >> 3)
def small_s1(x): return rotr(x, 17) ^ rotr(x, 19) ^ (x >> 10)


def round_(s, w, k):
    a, b, c, d, e, f, g, h = s
    t1 = (h + big_s1(e) + ((e & f) ^ (~e & MASK & g)) + k + w) & MASK
    t2 = (big_s0(a) + ((a & b) ^ (a & c) ^ (b & c))) & MASK
    return [(t1 + t2) & MASK, a, b, c, (d + t1) & MASK, e, f, g]


def pad(msg):
    """The 16 words of a message that fits in one block (up to 55 bytes), big-endian."""
    bits = len(msg) * 8
    m = msg + b"\x80" + b"\x00" * ((55 - len(msg)) % 64) + bits.to_bytes(8, "big")
    assert len(m) == 64, "one block only: up to 55 bytes"
    return [int.from_bytes(m[4 * j:4 * j + 4], "big") for j in range(16)]


def schedule(msg):
    w = pad(msg)
    for t in range(16, 64):
        w.append((small_s1(w[t - 2]) + w[t - 7] + small_s0(w[t - 15]) + w[t - 16]) & MASK)
    return w


def digest_words(msg):
    w = schedule(msg); s = IV[:]
    for t in range(64):
        s = round_(s, w[t], K[t])
    return [(x + y) & MASK for x, y in zip(IV, s)]


def hexwords(ws): return "".join("%08x" % x for x in ws)


def secret(i, b):
    """The fixed demo secrets of the Lamport parts: SHA-256 of a short text."""
    return hashlib.sha256(f"lamport demo secret {i} {b}".encode()).digest()


# ---------------------------------------------------------------- the block program of parts 05, 07, 08
WIN = [f"w{i}" for i in range(16)]
OUT = WIN + ["w"] + ["p" + n for n in NAMES] + list(NAMES) + [f"d{i}" for i in range(8)] + ["ok"]
FEED = ["m", "k", "p", "r"] + [f"q{i}" for i in range(8)]


def feed_records(blocks):
    """blocks: list of (message, eight words to compare at the last step)."""
    recs = []
    for msg, q in blocks:
        w = pad(msg)
        for t in range(64):
            recs.append(dict(m=w[t] if t < 16 else 0, k=K[t], p=0 if t < 16 else 1, r=1 if t == 0 else 0,
                             **{f"q{i}": (q[i] if t == 63 else 0) for i in range(8)}))
    return recs


def run_block_program(recs):
    st = {n: 0 for n in OUT}; out = [dict(st)]
    for x in recs:
        n = {}
        n["w"] = ((small_s1(st["w14"]) + st["w9"] + small_s0(st["w1"]) + st["w0"]) & MASK) if x["p"] == 1 else x["m"]
        for i in range(15):
            n[f"w{i}"] = st[f"w{i + 1}"]
        n["w15"] = n["w"]
        for i, v in enumerate(NAMES):
            n["p" + v] = IV[i] if x["r"] == 1 else st[v]
        new = round_([n["p" + v] for v in NAMES], n["w"], x["k"])
        for i, v in enumerate(NAMES):
            n[v] = new[i]
            n[f"d{i}"] = (IV[i] + new[i]) & MASK
        n["ok"] = 1 if all(n[f"d{i}"] == x[f"q{i}"] for i in range(8)) else 0
        st = n; out.append(dict(st))
    return out


def flip_last_bit(ws): return ws[:7] + [ws[7] ^ 1]


def stream_line(rec, fields): return "{ " + ", ".join(f'{f}: "{rec[f]}"' for f in fields) + " }"


# ---------------------------------------------------------------- the streams and the expected values
def lamport_keys():
    sk = {(i, b): secret(i, b) for i in range(2) for b in (0, 1)}
    return sk, {ib: digest_words(sk[ib]) for ib in sk}


def plans():
    sk, pk = lamport_keys()
    abc, empty = digest_words(b"abc"), digest_words(b"")
    p05 = [(b"abc", abc), (b"", empty), (b"abc", flip_last_bit(abc))]
    order = [(0, 0), (0, 1), (1, 0), (1, 1)]
    p07 = [(sk[ib], [0] * 8) for ib in order]
    # message 1 0: the signature is sk[0][1], sk[1][0]; then a forger who saw it tries 1 1 at position 1
    # with the secret he saw (sk[1][0]) against the key of bit 1; then the real secret against a key
    # that differs from the real one in the last bit only
    p08 = [(sk[(0, 1)], pk[(0, 1)]), (sk[(1, 0)], pk[(1, 0)]), (sk[(1, 0)], pk[(1, 1)]), (sk[(0, 1)], flip_last_bit(pk[(0, 1)]))]
    return {"sha256_05_feed.in": p05, "sha256_07_feed.in": p07, "sha256_08_feed.in": p08}


def expected():
    """stream line -> {member: value} that the headers of parts 05, 07, 08 state."""
    e = {}
    for name, blocks in plans().items():
        out = run_block_program(feed_records(blocks)); part = name[7:9]
        for j in range(len(blocks)):
            step = 64 * (j + 1); row = out[step]
            fields = {"ok": row["ok"]} if part != "07" else {}
            if part in ("05", "07"):
                fields.update({f"d{i}": row[f"d{i}"] for i in range(8)})
            e.setdefault(part, []).append((f"st[{step}]", fields))
    return e


def self_test():
    for m in (b"abc", b"", b"x" * 55, b"abcdefghijklmnopqrstuvwxyz"):
        assert hexwords(digest_words(m)) == hashlib.sha256(m).hexdigest(), m
    sk, pk = lamport_keys()
    for ib in sk:
        assert hexwords(pk[ib]) == hashlib.sha256(sk[ib]).hexdigest()


def write():
    self_test()
    for name, blocks in plans().items():
        with open(os.path.join(HERE, name), "w") as f:
            for r in feed_records(blocks):
                f.write(stream_line(r, FEED) + "\n")
        print("wrote", name)


def check():
    self_test(); bad = 0
    for name, blocks in plans().items():
        want = "".join(stream_line(r, FEED) + "\n" for r in feed_records(blocks))
        have = open(os.path.join(HERE, name)).read()
        if have != want:
            bad += 1; print("DIFFERS", name)
    exp = expected()
    for part, rows in exp.items():
        path = next(os.path.join(ROOT, f) for f in os.listdir(ROOT) if f.startswith(f"sha256_{part}_") and f.endswith(".tau"))
        head = open(path).read().split("\nset charvar off", 1)[0]
        for stream, fields in rows:
            m = re.search(r"^# EXPECTED-FIELDS: " + re.escape(stream) + r" (.*)$", head, re.M)
            have = dict(p.split("=") for p in m.group(1).split()) if m else None
            if have != {k: str(v) for k, v in fields.items()}:
                bad += 1; print("DIFFERS", os.path.basename(path), stream)
    print("reference: hashlib agrees; streams and headers", "agree" if not bad else f"differ in {bad} places")
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        write()
    elif sys.argv[1:] == ["--check"]:
        sys.exit(1 if check() else 0)
    else:
        sys.exit("usage: reference.py --write | --check")
