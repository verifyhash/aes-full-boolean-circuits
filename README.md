# Full AES-128, AES-192 & AES-256 Boolean Circuits (`0 NOT` Gates): 5,600 ANDs, 26,456 Gates, AD 30, and GD 148

Verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**zero `NOT` gates, zero dead gates**) implementing full **FIPS PUB 197 AES-128, AES-192, and AES-256 encryption `E_k(m)` including full key expansion**.

> **Component Attribution & Contribution:** These 24 full-cipher circuits are synthesized from published S-box and MixColumns subcircuits in the **NIST Circuit Complexity Project** (`usnistgov/Circuits/data/slp/aes/aes-sbox/` — Oct 2026 additions including M. Nasr's 28-AND S-boxes, 103/104/105-gate Boyar–Peralta/Maximov–Ekdahl/NIST S-boxes, 35-AND AD-3 S-boxes, and GD-11 S-boxes — and `aes-mixcols/aes-mixcols-xor88-depth5` / `aes-mixcols-xor97-depth3`). NIST's current published full-cipher table (`data/slp/aes/aes-encipher/`, Sep 2026) was compiled prior to these Oct 2026 S-boxes and incurs a `+3` to `+6` gate-depth key-schedule stall on depth-3 MixColumns circuits. This release contributes:
> 1. **Deferred-polarity zero-gate `RCON` folding** (matching the exact `2,688`-XOR key-schedule + AddRoundKey count on AES-128 with `0 NOT`),
> 2. **Prefix-balanced key-schedule scheduling** (`P23 = W[i-5] ^ W[i-4]` off-critical-path) on the low-GD circuits (`a35_ad3_fast`, `a48_ad4_mingd`), eliminating the key-schedule gate-depth stall to reach the exact data-path floor `Nr*GD_S + (Nr-1)*GD_MC + (Nr+1)` (`GD = 148/178/208` for AES-128/192/256 and `GD = 168/202/236` at `AD = 30/36/42`), and
> 3. **Verified full-cipher Pareto circuits** strictly advancing every headline metric of NIST `aes-encipher/` (Sep 2026) and Bristol Fashion across all three FIPS 197 key sizes.

## Headline Results & Literature Comparison

### 1. `AES-128(k, m)` (256 inputs → 128 outputs; 200 S-boxes)

| Circuit / Source | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Per-Circuit Comparison vs NIST `aes-encipher/` (Sep 2026) & BF |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Bristol Fashion (`aes_128.txt`)** | 36,663 | 6,400 | 28,176 | 0 | 2,087 | — | 60 | Smart et al. MPC-Circuits baseline |
| **NIST Sep 2026 `a5800-ad50`** | 33,656 | 5,800 | 23,840 | 4,016 | 0 | 388 | 50 | Prior min-AND full AES-128 (`usnistgov/Circuits/aes-encipher/`) |
| **NIST Sep 2026 `a6400-ad50`** | 27,856 | 6,400 | 20,840 | 616 | 0 | 286 | 50 | Prior min-gate full AES-128 |
| **NIST Sep 2026 `a6800-ad40`** | 31,780 | 6,800 | 24,164 | 816 | 0 | 191 | 40 | Prior `AD=40` full AES-128 |
| **NIST Sep 2026 `a9400-ad30`** | 51,180 | 9,400 | 40,964 | 816 | 0 | 191 | 30 | Prior `AD=30` full AES-128 |
| **NIST Sep 2026 `a9000-ad40`** | 36,380 | 9,000 | 22,164 | 5,216 | 0 | 161 | 40 | Prior min-GD full AES-128 |
| **`aes128_a28_ad5_g124`** *(this release)* | **30,656** | **5,600** | 19,840 | 5,216 | **0** | **326** | **50** | Strictly beats NIST `a5800-ad50` on all metrics (`-200A, -3,000g, -62 GD`, equal `AD=50`) |
| **`aes128_a28_ad4_g131`** *(this release)* | **32,056** | **5,600** | 17,840 | 8,616 | **0** | **357** | **40** | Strictly beats NIST `a5800-ad50` on all metrics (`-200A, -1,600g, -31 GD, -10 AD`) |
| **`aes128_a32_ad7_g103`** *(this release)* | **26,456** | **6,400** | 18,040 | 2,016 | **0** | **367** | **70** | Smallest total gates in this release (`-1,400g` vs NIST `27,856g` at equal `6,400A`; trades `+20 AD, +81 GD`) |
| **`aes128_a32_ad5_g104`** *(this release)* | **26,656** | **6,400** | 19,240 | 1,016 | **0** | **347** | **50** | `-1,200g` vs NIST `27,856g` at equal `6,400A, AD=50` (trades `+61 GD`) |
| **`aes128_a33_ad4_g105`** *(this release)* | **26,856** | **6,600** | 19,040 | 1,216 | **0** | **297** | **40** | `-200A, -4,924g` vs NIST `a6800-ad40` at equal `AD=40` (trades `+106 GD`) |
| **`aes128_a35_ad3_g139`** *(this release)* | **33,656** | **7,000** | 19,040 | 7,616 | **0** | **317** | **30** | `-2,400A, -17,524g` vs NIST `a9400-ad30` at equal `AD=30` (trades `+126 GD`) |
| **`aes128_a35_ad3_fast`** *(this release)* | **43,100** | **7,000** | 30,284 | 5,816 | **0** | **168** | **30** | Strictly beats NIST `a9400-ad30` on all metrics (`-2,400A, -8,080g, -23 GD`, equal `AD=30`; zero KS stall) |
| **`aes128_a48_ad4_mingd`** *(this release)* | **34,700** | **9,600** | 21,084 | 4,016 | **0** | **148** | **40** | Lowest GD in this release (`-13 GD, -1,680g` vs NIST `a9000-ad40` at equal `AD=40`; trades `+600A`) |

### 2. `AES-192(k, m)` (320 inputs → 128 outputs; 224 S-boxes)

| Circuit / Source | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Per-Circuit Comparison vs NIST `aes-encipher/` (Sep 2026) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Bristol Fashion (`aes_192.txt`)** | 41,565 | 7,168 | 32,080 | 0 | 2,317 | — | 72 | Smart et al. MPC-Circuits baseline |
| **NIST Sep 2026 `a6496-ad60`** | 38,144 | 6,496 | 27,160 | 4,488 | 0 | 466 | 60 | Prior min-AND full AES-192 |
| **NIST Sep 2026 `a7168-ad60`** | 31,648 | 7,168 | 23,800 | 680 | 0 | 344 | 60 | Prior min-gate full AES-192 |
| **NIST Sep 2026 `a7616-ad48`** | 36,076 | 7,616 | 27,556 | 904 | 0 | 226 | 48 | Prior `AD=48` full AES-192 |
| **NIST Sep 2026 `a10528-ad36`** | 57,804 | 10,528 | 46,372 | 904 | 0 | 226 | 36 | Prior `AD=36` full AES-192 |
| **NIST Sep 2026 `a10080-ad48`** | 41,228 | 10,080 | 25,316 | 5,832 | 0 | 190 | 48 | Prior min-GD full AES-192 |
| **`aes192_a28_ad5_g124`** *(this release)* | **34,784** | **6,272** | 22,680 | 5,832 | **0** | **392** | **60** | Strictly beats NIST `a6496-ad60` (`-224A, -3,360g, -74 GD`) |
| **`aes192_a28_ad4_g131`** *(this release)* | **36,352** | **6,272** | 20,440 | 9,640 | **0** | **429** | **48** | Strictly beats NIST `a6496-ad60` (`-224A, -1,792g, -37 GD, -12 AD`) |
| **`aes192_a32_ad7_g103`** *(this release)* | **30,080** | **7,168** | 20,664 | 2,248 | **0** | **441** | **84** | Smallest gates (`-1,568g` vs NIST `31,648g`; trades `+24 AD, +97 GD`) |
| **`aes192_a32_ad5_g104`** *(this release)* | **30,304** | **7,168** | 22,008 | 1,128 | **0** | **417** | **60** | `-1,344g` vs NIST `31,648g` at equal `7,168A, AD=60` (trades `+73 GD`) |
| **`aes192_a33_ad4_g105`** *(this release)* | **30,528** | **7,392** | 21,784 | 1,352 | **0** | **357** | **48** | `-224A, -5,548g` vs NIST `a7616-ad48` (trades `+131 GD`) |
| **`aes192_a35_ad3_g139`** *(this release)* | **38,144** | **7,840** | 21,784 | 8,520 | **0** | **381** | **36** | `-2,688A, -19,660g` vs NIST `a10528-ad36` (trades `+155 GD`) |
| **`aes192_a35_ad3_fast`** *(this release)* | **49,100** | **7,840** | 34,756 | 6,504 | **0** | **202** | **36** | Strictly beats NIST `a10528-ad36` (`-2,688A, -8,704g, -24 GD`) |
| **`aes192_a48_ad4_mingd`** *(this release)* | **39,692** | **10,752** | 24,452 | 4,488 | **0** | **178** | **48** | Lowest GD (`-12 GD, -1,536g` vs NIST `a10080-ad48`; trades `+672A`) |

### 3. `AES-256(k, m)` (384 inputs → 128 outputs; 276 S-boxes)

| Circuit / Source | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Per-Circuit Comparison vs NIST `aes-encipher/` (Sep 2026) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Bristol Fashion (`aes_256.txt`)** | 50,666 | 8,832 | 39,008 | 0 | 2,826 | — | 84 | Smart et al. MPC-Circuits baseline |
| **NIST Sep 2026 `a8004-ad70`** | 46,524 | 8,004 | 32,993 | 5,527 | 0 | 544 | 70 | Prior min-AND full AES-256 |
| **NIST Sep 2026 `a8832-ad70`** | 38,520 | 8,832 | 28,853 | 835 | 0 | 402 | 70 | Prior min-gate full AES-256 |
| **NIST Sep 2026 `a9384-ad56`** | 43,956 | 9,384 | 33,461 | 1,111 | 0 | 264 | 56 | Prior `AD=56` full AES-256 |
| **NIST Sep 2026 `a12972-ad42`** | 70,728 | 12,972 | 56,645 | 1,111 | 0 | 264 | 42 | Prior `AD=42` full AES-256 |
| **NIST Sep 2026 `a12420-ad56`** | 50,304 | 12,420 | 30,701 | 7,183 | 0 | 222 | 56 | Prior min-GD full AES-256 |
| **`aes256_a28_ad5_g124`** *(this release)* | **42,384** | **7,728** | 27,473 | 7,183 | **0** | **458** | **70** | Strictly beats NIST `a8004-ad70` (`-276A, -4,140g, -86 GD`) |
| **`aes256_a28_ad4_g131`** *(this release)* | **44,316** | **7,728** | 24,713 | 11,875 | **0** | **501** | **56** | Strictly beats NIST `a8004-ad70` (`-276A, -2,208g, -43 GD, -14 AD`) |
| **`aes256_a32_ad7_g103`** *(this release)* | **36,588** | **8,832** | 24,989 | 2,767 | **0** | **515** | **98** | Smallest gates (`-1,932g` vs NIST `38,520g`; trades `+28 AD, +113 GD`) |
| **`aes256_a32_ad5_g104`** *(this release)* | **36,864** | **8,832** | 26,645 | 1,387 | **0** | **487** | **70** | `-1,656g` vs NIST `38,520g` at equal `8,832A, AD=70` (trades `+85 GD`) |
| **`aes256_a33_ad4_g105`** *(this release)* | **37,140** | **9,108** | 26,369 | 1,663 | **0** | **417** | **56** | `-276A, -6,816g` vs NIST `a9384-ad56` (trades `+153 GD`) |
| **`aes256_a35_ad3_g139`** *(this release)* | **46,524** | **9,660** | 26,369 | 10,495 | **0** | **445** | **42** | `-3,312A, -24,204g` vs NIST `a12972-ad42` (trades `+181 GD`) |
| **`aes256_a35_ad3_fast`** *(this release)* | **59,136** | **9,660** | 41,465 | 8,011 | **0** | **236** | **42** | Strictly beats NIST `a12972-ad42` (`-3,312A, -11,592g, -28 GD`) |
| **`aes256_a48_ad4_mingd`** *(this release)* | **47,544** | **13,248** | 28,769 | 5,527 | **0** | **208** | **56** | Lowest GD (`-14 GD, -2,760g` vs NIST `a12420-ad56`; trades `+828A`) |

All 24 circuits pass 128-vector bitsliced verification including the official **FIPS PUB 197 Appendix C** test vectors (`AES-128`, `AES-192`, `AES-256`), with zero dead gates, zero `NOT` gates, and must-fail mutation controls. No claim of proven global lower-bound optimality is made.

## Bit Order & Format

- Byte-by-byte LSB-first: `k{b*8+i+1}` = bit `i` (LSB=0) of key byte `b`; `m{b*8+i+1}` = bit `i` of plaintext byte `b`; `y{b*8+i+1}` = bit `i` of ciphertext byte `b` (standard FIPS 197 column-major byte order).
- Strictly 2-input `{AND, XOR, XNOR}` in NIST `.slp` syntax (`OP OUT IN1 IN2`).

## References

- **FIPS PUB 197** (2001, updated 2023), *Advanced Encryption Standard (AES)*.
- **NIST Circuit Complexity Project** (`https://github.com/usnistgov/Circuits`): `data/slp/aes/aes-encipher/` (Sep 2026 full-cipher baselines), `data/slp/aes/aes-sbox/` (Oct 2026 S-box library including M. Nasr 28-AND S-boxes, Boyar–Peralta / Maximov–Ekdahl / NIST S-boxes), and `data/slp/aes/aes-mixcols/` (`xor88-depth5`, `xor97-depth3`).
- **N. Smart et al.**, *Bristol Fashion MPC-Circuits* (`aes_128.txt`, `aes_192.txt`, `aes_256.txt`).
- **J. Boyar & R. Peralta** (SEA 2010; J. Cryptology 2013); **A. Maximov & P. Ekdahl** (TCHES 2019, ePrint 2019/802); **Z. Xiang et al.** (CRYPTO 2020, 88/92-XOR MixColumns).

## Reproducibility & Verification

```bash
sha256sum -c SHA256SUMS
python3 verify_aes_circuits.py
```

## License

MIT License. See `LICENSE`.
