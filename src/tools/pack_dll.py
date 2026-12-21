r"""Pack current translations into a copy of GTA6_container.dll (in-place pool + hash table).

Layout (verified 2026-12-20):
  hash table: 0x7fdb0 .. 0x945f30  = 575,000 x 16-byte records [0, rel, len, hash]
              sorted by hash ascending; rel is relative to POOL_START; len includes NUL.
  text pool : 0x945f3c .. 0x20d42e5  (24,699,817 bytes, UTF-8, NUL-terminated strings)
              first 0x2d bytes = orphan string, kept untouched; records start at rel=0x2d.

Output keeps the exact same file size and addresses: only table rel/len fields and
the pool bytes are rewritten; all bytes after the pool are untouched.
Untranslated hashes fall back to the English en-US.tsv text.

Two size-preserving post-steps are applied on every build:
  - the container's embedded license notice block(s) in .rdata are replaced with
    the ANW notice (same length, space-padded), so no offsets shift;
  - the trailer section padding receives the signature
    "Indonesia Localization (c) 2026 Attala, ANW".

Usage: python tools\pack_dll.py [--dll <container.dll>] [--out <out.dll>]
"""
import argparse
import csv
import glob
import hashlib
import io
import json
import os
import re
import struct
import sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# Source = pristine original backup (never edit it). Output = ANWindonesia.dll.
DLL_SRC = os.environ.get("GTA6_CONTAINER_DLL", os.path.join(BASE, "container", "GTA6_container.dll"))
DLL_OUT = os.path.join(BASE, "out", "ANWindonesia.dll")
MANIFEST = os.path.join(BASE, "en_source", "dll_pack_manifest.txt")
# Installed mod file: <loader>/mods/ANWindonesia.dll (see docs/INSTALL.md)

POOL_START, POOL_END = 0x945F3C, 0x20D42E5
TAB_START, NENT = 0x7FDB0, 575000
HEADER_LEN = 0x2D
# The resource holding the table + pool starts 44 bytes before TAB_START; its
# header begins with the container magic b"GTA6TR01". Notice block 2 sits
# immediately before it and has NO NUL terminator, so patch_notice must cap
# the block at RES_START (never overwrite the header magic/version).
RES_START = TAB_START - 44
RES_MAGIC = b"GTA6TR01"

# --- embedded notice + trailer signature (size-preserving) ---
NOTICE = (
    "INDONESIA LOCALIZATION - COPYRIGHT NOTICE & LICENSE\n"
    "[ANWINDONESIA-NOTICE-v4]\n"
    "================================================================================\n"
    "\n"
    "Copyright (c) 2026 Attala, ANW (Indonesia Localization / ANWindonesia).\n"
    "All rights reserved. Repository: https://github.com/attala28/ANWindonesia\n"
    "\n"
    "This mod translates GTA VI dialogue, UI text, and social media content into\n"
    "Bahasa Indonesia. Original game text remains the property of Rockstar Games /\n"
    "Take-Two Interactive.\n"
    "\n"
    "LICENSE: PolyForm Noncommercial License 1.0.0. You may use, copy, modify,\n"
    "and redistribute this mod for noncommercial purposes, subject to keeping\n"
    "this notice and the license text intact. Selling is not permitted. See the\n"
    "LICENSE file in the project repository for the full license text.\n"
    "\n"
    "THIRD-PARTY: the binary structure (winmm.dll proxy and text lookup engine)\n"
    "derives from a proprietary base container by Turkce Oyna (all rights\n"
    "reserved). The Indonesian catalog and tooling are original work of Attala, ANW.\n"
    "\n"
    "CATATAN (BAHASA INDONESIA):\n"
    "Mod terjemahan fans ke Bahasa Indonesia untuk teks dialog, UI, dan media\n"
    "sosial di GTA VI. Teks asli game milik Rockstar Games / Take-Two Interactive.\n"
    "Dirilis dengan lisensi PolyForm Noncommercial 1.0.0: boleh dipakai,\n"
    "dimodifikasi, dan dibagikan untuk keperluan nonkomersial, dengan syarat\n"
    "notice ini tetap dilampirkan. Dilarang menjual.\n"
    "================================================================================"
).encode("utf-8")

SIGNATURE = b"Indonesia Localization (c) 2026 Attala, ANW"


def patch_notice(data):
    """Replace the container's embedded license notice block(s) with the ANW
    notice. Each block is NUL-terminated OR ends right before the resource
    header at RES_START (block 2 has no NUL); the replacement keeps the
    block's exact byte length (space-padded) so no file offsets shift.
    Returns the number of blocks replaced."""
    marker = b"TURKCE OYNA"  # upstream container marker (searched to locate the notice block)
    pos, n = 0, 0
    while True:
        i = data.find(marker, pos)
        if i < 0:
            break
        end = data.find(b"\x00", i)
        if end < 0:
            break
        if i < RES_START <= end:  # block abuts the resource header: cap it (no NUL)
            end = RES_START
        ln = end - i
        if ln >= len(NOTICE):
            data[i:end] = NOTICE + b" " * (ln - len(NOTICE))
        else:  # should never happen with the known container
            data[i:end] = NOTICE[:ln]
        n += 1
        pos = i + ln
    return n


def apply_signature(data):
    """Write the ANW signature into the trailing zero padding (size unchanged)."""
    tz = len(data) - len(data.rstrip(b"\x00"))
    if tz >= len(SIGNATURE):
        data[len(data) - tz:] = SIGNATURE + b"\x00" * (tz - len(SIGNATURE))
    return tz

_ESC = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\"}


def unesc(s):
    return re.sub(r"\\(.)", lambda m: _ESC.get(m.group(1), m.group(0)), s)


def load_translations(worklist_path, results_dir):
    """line_no -> latest translation from all checkpoints (api_results/*/*.json)."""
    wl = [ln.rstrip("\n").split("\t")
          for ln in io.open(worklist_path, encoding="utf-8")]
    cov, cov_mt = {}, {}
    for f in sorted(glob.glob(os.path.join(results_dir, "*", "*.json")),
                    key=os.path.getmtime):
        try:
            j = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        st = j.get("start", 0)
        mt = os.path.getmtime(f)
        for k, v in j.get("got", {}).items():
            n = int(k)
            if n < st:  # stray key from a malformed model response (pre-fix checkpoints)
                continue
            if n not in cov or mt > cov_mt[n]:
                cov[n] = v
                cov_mt[n] = mt

    memo = {}

    def resolve(n, depth=0):
        if n in cov:
            return cov[n]
        if depth > 8 or n < 0 or n >= len(wl):
            return None
        if n in memo:
            return memo[n]
        t = None
        p = wl[n]
        if p[0] == "DUP" and len(p) > 4 and p[4].isdigit():
            t = resolve(int(p[4]), depth + 1)
        memo[n] = t
        return t

    return wl, cov, resolve


OB = os.path.join(BASE, "en_source", "manual_overrides.tsv")


def load_overrides(worklist_path, wl_hash):
    """line_no -> text overrides (manual fixes that win over checkpoints).

    Overrides are keyed by the canonical line's hash, then EXPANDED to every
    DUP row whose canonical line is overridden: the game may request any of
    the DUP hashes (different UI groups), so fixing only the canonical hash
    leaves the DUP hashes showing the old text (found 2026-12-21: Defuse
    DUP hashes still displayed "Jinakkan" while canonical showed "Tenangkan").
    """
    if not os.path.exists(OB):
        return {}
    by_line = {}
    for ln in io.open(OB, encoding="utf-8"):
        if not ln.strip() or ln.startswith("line_no\t"):
            continue
        p = ln.rstrip("\n").split("\t")
        if len(p) >= 2 and p[0].isdigit():
            by_line[int(p[0])] = p[1]
    out = {}
    for n, text in by_line.items():
        h = wl_hash[n] if 0 <= n < len(wl_hash) else None
        if h is not None:
            out[h] = text
    try:
        wl = [ln.rstrip("\n").split("\t")
              for ln in io.open(worklist_path, encoding="utf-8")]
    except Exception:
        return out

    def canon(i, depth=0):
        if depth > 8 or i < 0 or i >= len(wl):
            return i
        p = wl[i]
        if p[0] == "DUP" and len(p) > 4 and p[4].isdigit():
            c = int(p[4])
            return canon(c, depth + 1) if c != i else i
        return i

    for i in range(len(wl)):
        if i < len(wl_hash) and wl_hash[i] is not None:
            c = canon(i)
            if c in by_line:
                out[wl_hash[i]] = by_line[c]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dll", default=DLL_SRC)
    ap.add_argument("--out", default=DLL_OUT)
    a = ap.parse_args()

    data = bytearray(open(a.dll, "rb").read())
    pool_len = POOL_END - POOL_START
    print("source DLL: %s (%d bytes)" % (a.dll, len(data)))
    n_notice = patch_notice(data)
    print("notice blocks replaced: %d" % n_notice)

    # --- load en-US (index-aligned with worklist rows) ---
    rows = list(csv.reader(
        io.open(os.path.join(BASE, "en_source", "en-US.tsv"), encoding="utf-8", newline=""),
        delimiter="\t"))[1:]
    en_txt, wl_hash = {}, []
    for i, r in enumerate(rows):
        try:
            h = int(r[3], 16)
        except Exception:
            h = None
        wl_hash.append(h)
        if h is not None:
            en_txt.setdefault(h, unesc(r[6]))

    wl, cov, resolve = load_translations(
        os.path.join(BASE, "en_source", "worklist.tsv"),
        os.path.join(BASE, "en_source", "api_results"))
    if len(wl) != len(rows):
        sys.exit("worklist rows (%d) != en-US rows (%d)" % (len(wl), len(rows)))

    # hash -> translation
    trans = {}
    n_trans = n_dup = 0
    for i, p in enumerate(wl):
        h = wl_hash[i]
        if h is None:
            continue
        t = resolve(i)
        if t is not None and h not in trans:
            trans[h] = t
            if p[0] == "TRANS":
                n_trans += 1
            else:
                n_dup += 1
    print("translations mapped to hashes: %d (TRANS %d, DUP-filled %d)" % (
        len(trans), n_trans, n_dup))

    ov = load_overrides(os.path.join(BASE, "en_source", "worklist.tsv"), wl_hash)
    if ov:
        trans.update(ov)
        print("manual overrides applied: %d" % len(ov))

    # AUTOKEEP rows (handles, emoji/markup, numbers, proper names) are kept
    # verbatim on purpose: count them as kept strings, not as untranslated
    # English fallback.
    n_autokeep = 0
    for i, p in enumerate(wl):
        if p[0] != "AUTOKEEP":
            continue
        h = wl_hash[i]
        if h is None or h in trans:
            continue
        trans[h] = en_txt.get(h, "")
        n_autokeep += 1
    if n_autokeep:
        print("autokeep strings kept verbatim: %d" % n_autokeep)

    # --- rebuild pool in table order ---
    # QUIRK (verified in-game 2026-12-20): the mod's hash lookup behaves like
    # upper_bound (first record with hash STRICTLY GREATER than the requested one),
    # so requesting hash H at index i returns the string of record i+1.
    # => record j (j>=1) must hold the text for hash at index j-1; record 0 gets the
    #    last text (wrap). Hash fields themselves stay unchanged.
    pool = bytearray(data[POOL_START:POOL_END])
    out_pool = bytearray(pool[:HEADER_LEN])
    hashes = []
    texts = []
    n_tr = n_en = 0
    for i in range(NENT):
        z, rel, ln, h = struct.unpack_from("<4I", data, TAB_START + i * 16)
        hashes.append(h)
        t = trans.get(h)
        if t is not None:
            n_tr += 1
        else:
            t = en_txt.get(h, "")
            n_en += 1
        b = t.encode("utf-8")
        if b"\x00" in b:
            b = b.replace(b"\x00", b"")
        texts.append(b)
    shifted = [texts[-1]] + texts[:-1]  # record j -> text of hash j-1 (record 0 wraps)
    recs = []
    for j in range(NENT):
        b = shifted[j]
        rel2 = len(out_pool)
        ln2 = len(b) + 1
        out_pool += b + b"\x00"
        recs.append((0, rel2, ln2, hashes[j]))
    if len(out_pool) > pool_len:
        sys.exit("new pool %d > capacity %d (over by %d)" % (
            len(out_pool), pool_len, len(out_pool) - pool_len))
    used = len(out_pool)
    out_pool += b"\x00" * (pool_len - len(out_pool))
    print("pool: translated=%d, english_fallback=%d, used=%d / %d bytes (%.1f%%), spare=%d" % (
        n_tr, n_en, used, pool_len, used / pool_len * 100, pool_len - used))

    # --- write into DLL copy ---
    data[POOL_START:POOL_END] = out_pool
    for i, r in enumerate(recs):
        struct.pack_into("<4I", data, TAB_START + i * 16, *r)
    tz = apply_signature(data)
    if tz < len(SIGNATURE):
        print("warning: trailer padding %d bytes < signature (%d); skipped" % (tz, len(SIGNATURE)))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "wb").write(data)

    # --- verify output ---
    chk = open(a.out, "rb").read()
    assert len(chk) == len(data)
    bad = 0
    for i in (0, 1, 2, 1000, 50000, 177175, NENT - 1):
        z, rel, ln, h = struct.unpack_from("<4I", chk, TAB_START + i * 16)
        if chk[POOL_START + rel + ln - 1] != 0:
            bad += 1
    # verify all records quickly
    for i in range(0, NENT, 97):
        z, rel, ln, h = struct.unpack_from("<4I", chk, TAB_START + i * 16)
        if not (POOL_START <= POOL_START + rel < POOL_END and POOL_START + rel + ln <= POOL_END
                and chk[POOL_START + rel + ln - 1] == 0 and z == 0):
            bad += 1
    # compare untouched regions
    same_head = chk[:TAB_START] == data[:TAB_START]
    same_tail = chk[POOL_END:] == data[POOL_END:]
    # simulate the mod's lookup (upper_bound quirk): request hash h_i -> record i+1 text
    sim_bad = 0
    for i in (0, 1, 2, 1000, 50000, 177175, 300000, NENT - 2):
        z, rel, ln, h = struct.unpack_from("<4I", chk, TAB_START + (i + 1) * 16)
        got = chk[POOL_START + rel: POOL_START + rel + ln - 1]
        if got != texts[i]:
            sim_bad += 1
            if sim_bad <= 3:
                print("  SIM MISMATCH i=%d want=%r got=%r" % (i, texts[i][:40], got[:40]))
    print("verify shifted lookup: sim_bad=%d" % sim_bad)
    hdr_ok = (chk[RES_START:RES_START + 8] == RES_MAGIC
              and chk[RES_START + 8:RES_START + 12] == b"\x01\x00\x00\x00")
    print("verify resource header @0x%x: %s" % (RES_START, "OK" if hdr_ok else "BROKEN"))
    if not hdr_ok:
        sys.exit("resource header at 0x%x was damaged (magic/version overwritten)" % RES_START)
    sha = hashlib.sha256(chk).hexdigest()
    print("verify: bad=%d | bytes before table identical=%s | bytes after pool identical=%s" % (
        bad, same_head, same_tail))
    print("output: %s (%d bytes) sha256=%s" % (a.out, len(chk), sha))

    # --- manifest ---
    import datetime
    with io.open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
        f.write("# DLL pack manifest - %s\n" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        f.write("# source: base game container DLL (pristine local backup)  sha256=%s\n" % hashlib.sha256(open(a.dll, "rb").read()).hexdigest())
        f.write("# output: ANWindonesia.dll  sha256=%s\n" % sha)
        f.write("# table: 0x%x .. 0x%x (%d records) | pool: 0x%x .. 0x%x (%d bytes)\n" % (
            TAB_START, TAB_START + NENT * 16, NENT, POOL_START, POOL_END, pool_len))
        f.write("# hashes: translated=%d english_fallback=%d total=%d (autokeep kept-as-is=%d)\n" % (n_tr, n_en, NENT, n_autokeep))
        f.write("# pool used=%d spare=%d bytes\n" % (used, pool_len - used))
        f.write("# translation sources: api_results/*/*.json (latest mtime wins) + DUP resolve + manual overrides\n")
        f.write("# notice: %d embedded container license block(s) replaced with ANW notice (size-preserving)\n" % n_notice)
        f.write("# signature: \"Indonesia Localization (c) 2026 ANW\" written into %d-byte trailer padding\n" % tz)
    print("manifest:", MANIFEST)


if __name__ == "__main__":
    main()
