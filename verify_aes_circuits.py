#!/usr/bin/env python3
"""Zero-dependency pure-Python verifier for VerifyHash AES-128/192/256 Boolean circuits (FIPS PUB 197)."""
import json, os, random

# Self-contained pure-Python FIPS 197 AES reference (no external packages needed!)
def _gf_mul(a, b):
    r = 0
    for _ in range(8):
        if b & 1: r ^= a
        hi = a & 0x80; a = (a << 1) & 0xFF
        if hi: a ^= 0x1B
        b >>= 1
    return r
def _gf_inv(a):
    if a == 0: return 0
    r, b, e = 1, a, 254
    while e:
        if e & 1: r = _gf_mul(r, b)
        b = _gf_mul(b, b); e >>= 1
    return r
def _rotl8(x, k): return ((x << k) | (x >> (8 - k))) & 0xFF
SBOX = [(_gf_inv(x) ^ _rotl8(_gf_inv(x), 1) ^ _rotl8(_gf_inv(x), 2) ^ _rotl8(_gf_inv(x), 3) ^ _rotl8(_gf_inv(x), 4) ^ 0x63) for x in range(256)]
RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]

def aes_encrypt_ref(key_bytes, pt_bytes):
    Nk = len(key_bytes) // 4
    Nr = Nk + 6
    W = [list(key_bytes[4*i:4*i+4]) for i in range(Nk)]
    for i in range(Nk, 4 * (Nr + 1)):
        t = list(W[i - 1])
        if i % Nk == 0:
            t = [SBOX[t[1]] ^ RCON[i // Nk - 1], SBOX[t[2]], SBOX[t[3]], SBOX[t[0]]]
        elif Nk == 8 and i % Nk == 4:
            t = [SBOX[b] for b in t]
        W.append([W[i - Nk][j] ^ t[j] for j in range(4)])
    s = [list(pt_bytes[4*c:4*c+4]) for c in range(4)]
    for c in range(4): s[c] = [s[c][r] ^ W[c][r] for r in range(4)]
    for rnd in range(1, Nr + 1):
        s = [[SBOX[s[c][r]] for r in range(4)] for c in range(4)]
        s = [[s[(c + r) % 4][r] for r in range(4)] for c in range(4)]
        if rnd < Nr:
            for c in range(4):
                a0, a1, a2, a3 = s[c]
                s[c] = [
                    _gf_mul(2, a0) ^ _gf_mul(3, a1) ^ a2 ^ a3,
                    a0 ^ _gf_mul(2, a1) ^ _gf_mul(3, a2) ^ a3,
                    a0 ^ a1 ^ _gf_mul(2, a2) ^ _gf_mul(3, a3),
                    _gf_mul(3, a0) ^ a1 ^ a2 ^ _gf_mul(2, a3),
                ]
        for c in range(4): s[c] = [s[c][r] ^ W[4*rnd + c][r] for r in range(4)]
    return bytes(s[c][r] for c in range(4) for r in range(4))

KAT_PT = bytes.fromhex("00112233445566778899aabbccddeeff")
KAT_KEYS = {
    128: bytes.fromhex("000102030405060708090a0b0c0d0e0f"),
    192: bytes.fromhex("000102030405060708090a0b0c0d0e0f1011121314151617"),
    256: bytes.fromhex("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f"),
}
KAT_CTS = {
    128: bytes.fromhex("69c4e0d86a7b0430d8cdb78070b4c55a"),
    192: bytes.fromhex("dda97ca4864cdfe06eaf70a0ec0d7191"),
    256: bytes.fromhex("8ea2b7ca516745bfeafc49904b496089"),
}

def parse_slp(path):
    gates, in_slp = [], False
    with open(path) as f:
        for line in f:
            s = line.strip()
            if s == "begin SLP": in_slp = True; continue
            if s == "end SLP": break
            if not in_slp or not s or s.startswith("#"): continue
            op, out, a, b = s.split()
            assert op in ("AND", "XOR", "XNOR"), f"Forbidden op {op}"
            gates.append((op, out, a, b))
    return gates

def check_circuit(entry, root, nvec=128):
    kb = entry["key_bits"]
    assert aes_encrypt_ref(KAT_KEYS[kb], KAT_PT) == KAT_CTS[kb]
    gates = parse_slp(os.path.join(root, entry["file"]))
    in_names = [f"k{i+1}" for i in range(kb)] + [f"m{i+1}" for i in range(128)]
    out_names = [f"y{i+1}" for i in range(128)]

    gd = {nm: 0 for nm in in_names}
    ad = {nm: 0 for nm in in_names}
    cnt = {"AND": 0, "XOR": 0, "XNOR": 0}
    prod = {}
    for op, out, a, b in gates:
        assert a in gd and b in gd and out not in gd
        cnt[op] += 1
        gd[out] = max(gd[a], gd[b]) + 1
        ad[out] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)
        prod[out] = (a, b)
    live = set(out_names); stack = list(out_names)
    while stack:
        w = stack.pop()
        if w in prod:
            a, b = prod[w]
            if a not in live: live.add(a); stack.append(a)
            if b not in live: live.add(b); stack.append(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    max_gd = max(gd[w] for w in out_names)
    max_ad = max(ad[w] for w in out_names)
    assert len(gates) == entry["total_gates"] and cnt["AND"] == entry["and"] and cnt["XOR"] == entry["xor"] and cnt["XNOR"] == entry["xnor"]
    assert max_gd == entry["gate_depth"] and max_ad == entry["and_depth"] and dead == 0

    rng = random.Random(20261211 + kb)
    keys = [KAT_KEYS[kb]] + [bytes(rng.getrandbits(8) for _ in range(kb // 8)) for _ in range(nvec - 1)]
    pts  = [KAT_PT] + [bytes(rng.getrandbits(8) for _ in range(16)) for _ in range(nvec - 1)]
    cts  = [aes_encrypt_ref(k, p) for k, p in zip(keys, pts)]

    def eval_c(mutate_last=False):
        env = {nm: 0 for nm in in_names}
        for v in range(nvec):
            bit = 1 << v
            for bi, bv in enumerate(keys[v]):
                for b in range(8):
                    if (bv >> b) & 1: env[f"k{bi*8+b+1}"] |= bit
            for bi, bv in enumerate(pts[v]):
                for b in range(8):
                    if (bv >> b) & 1: env[f"m{bi*8+b+1}"] |= bit
        mask = (1 << nvec) - 1
        last = len(gates) - 1
        for idx, (op, out, a, b) in enumerate(gates):
            if mutate_last and idx == last:
                op = "XNOR" if op == "XOR" else "XOR"
            va, vb = env[a], env[b]
            if op == "AND": env[out] = va & vb
            elif op == "XOR": env[out] = va ^ vb
            else: env[out] = (va ^ vb) ^ mask
        for bi in range(16):
            for b in range(8):
                exp = 0
                for v in range(nvec):
                    if (cts[v][bi] >> b) & 1: exp |= (1 << v)
                if env[f"y{bi*8+b+1}"] != exp: return False
        return True

    assert eval_c(False), f"Mismatch in {entry['name']}"
    assert not eval_c(True), f"Mutation did not fail in {entry['name']}"
    print(f"  [PASS] {entry['name']:22s} | {len(gates):6d}g | {cnt['AND']:5d}A | GD={max_gd:3d} | AD={max_ad:2d} | 0 NOT | 0 dead | 128/128 + mutation OK")

def main():
    root = os.path.dirname(os.path.abspath(__file__))
    idx = json.load(open(os.path.join(root, "circuits/index.json")))
    for e in idx:
        check_circuit(e, root)
    print(f"ALL {len(idx)} AES CIRCUITS VERIFIED.")

if __name__ == "__main__":
    main()
