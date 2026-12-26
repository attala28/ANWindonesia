#!/usr/bin/env python3
"""Export the ANWindonesia v1.2.0 container text pool to the clean loader TSV format.

Input  : the container-based v1.2.0 release DLL (tag v1.2.0; no longer shipped on
         main since v1.2.1). Recover it with:
             git show v1.2.0:release/ANWindonesia_v1.2.0.dll > ANWindonesia_v1.2.0.dll
         then pass --src ANWindonesia_v1.2.0.dll
Output : release/ANWindonesia/ANWindonesia.tsv (single file, 575,000 rows)
         Optional --split-rows N splits the output into parts (the loader reads
         every *.tsv in the data folder, so both layouts work).

The container resource holds 575,000 hash-table records and a UTF-8 text pool.
Because the container lookup uses upper_bound, the packer stores the text for
`hash[i]` in record `(i + 1) % N`; this script inverts that shift and writes:

    HASH_HEX <TAB> INDONESIAN_TEXT

Text is escaped exactly like the Rust loader's `escape_tsv`/`unescape_tsv`
(backslash, tab, newline; CR is dropped).  Comments (`#`) and empty lines are
ignored by the loader, and the loader concatenates every `*.tsv` in the data
folder (sorted by filename).
No English text or container code is exported.
"""
from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
DEFAULT_SRC = BASE / "release" / "ANWindonesia_v1.2.0.dll"
DEFAULT_OUT = BASE / "release" / "ANWindonesia" / "ANWindonesia.tsv"
DEFAULT_SPLIT_ROWS = 0

# Layout constants shared with src/tools/pack_dll.py (verified build v1.2.0).
RES_START = 0x7FDB0 - 44          # resource header, starts with b"GTA6TR01"
RES_MAGIC = b"GTA6TR01"
TAB_START = 0x7FDB0               # 575,000 x 16-byte records [u32 0, rel, len, hash]
NENT = 575_000
POOL_START = 0x945F3C
POOL_END = 0x20D42E5
RECORD_SIZE = 16


def escape_tsv(s: str) -> str:
    """Inverse of the Rust loader's `unescape_tsv` (matches `escape_tsv`)."""
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\r", "").replace("\n", "\\n")


def unescape_tsv(s: str) -> str:
    """Python reference implementation of the Rust loader's `unescape_tsv`."""
    out: list[str] = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == "t":
                out.append("\t")
                i += 2
                continue
            if nxt == "n":
                out.append("\n")
                i += 2
                continue
            if nxt == "\\":
                out.append("\\")
                i += 2
                continue
            out.append("\\")
            out.append(nxt)
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def load_container(path: Path) -> dict[int, str]:
    data = path.read_bytes()
    if len(data) < POOL_END:
        raise SystemExit(f"container too small: {len(data)} bytes")
    if data[RES_START:RES_START + len(RES_MAGIC)] != RES_MAGIC:
        raise SystemExit(
            f"unexpected resource magic at {RES_START:#x}: {data[RES_START:RES_START + 8]!r}"
        )

    records = [struct.unpack_from("<IIII", data, TAB_START + i * RECORD_SIZE) for i in range(NENT)]
    hashes = [r[3] for r in records]
    if any(hashes[i] >= hashes[i + 1] for i in range(NENT - 1)):
        raise SystemExit("hash table is not strictly sorted ascending")
    if len(set(hashes)) != NENT:
        raise SystemExit("duplicate hashes in container table")

    mapping: dict[int, str] = {}
    problems: list[str] = []
    for i in range(NENT):
        _, rel, ln, _ = records[(i + 1) % NENT]  # invert packer's 1-record upper_bound shift
        if ln == 0:
            problems.append(f"record {i}: zero length")
            continue
        start = POOL_START + rel
        end = start + ln
        if start < POOL_START or end > POOL_END:
            problems.append(f"record {i}: out of pool bounds")
            continue
        raw = data[start:end]
        if raw[-1] != 0:
            problems.append(f"hash {hashes[i]:08x}: missing NUL terminator")
            continue
        try:
            text = raw[:-1].decode("utf-8")
        except UnicodeDecodeError as exc:
            problems.append(f"hash {hashes[i]:08x}: invalid UTF-8 ({exc})")
            continue
        if "\x00" in text:
            problems.append(f"hash {hashes[i]:08x}: embedded NUL")
            continue
        mapping[hashes[i]] = text
    if problems:
        raise SystemExit("container validation failed:\n  " + "\n  ".join(problems[:20]))
    return mapping


def part_paths(out: Path, n_parts: int) -> list[Path]:
    return [out.parent / f"{out.stem}_p{i:02d}{out.suffix}" for i in range(1, n_parts + 1)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC, help="container DLL to read")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output TSV path/base name")
    ap.add_argument(
        "--split-rows",
        type=int,
        default=DEFAULT_SPLIT_ROWS,
        help=f"rows per TSV part (default {DEFAULT_SPLIT_ROWS} = single file; >0 splits into parts)",
    )
    args = ap.parse_args(argv)

    if not args.src.is_file():
        raise SystemExit(
            f"source DLL not found: {args.src}\n"
            "Hint: the v1.2.0 container DLL lives in git tag v1.2.0:\n"
            "  git show v1.2.0:release/ANWindonesia_v1.2.0.dll > ANWindonesia_v1.2.0.dll\n"
            "  python src/tools/export_loader_tsv.py --src ANWindonesia_v1.2.0.dll"
        )
    mapping = load_container(args.src)

    # Round-trip validation of the escaping before writing anything.
    for h, text in mapping.items():
        enc = escape_tsv(text)
        if "\t" in enc or "\n" in enc or "\r" in enc:
            raise SystemExit(f"escaping failed for hash {h:08x}")
        if unescape_tsv(enc) != text.replace("\x00", ""):
            raise SystemExit(f"escape round-trip failed for hash {h:08x}")

    rows: list[str] = []
    empty = multiline = non_ascii = max_len = 0
    for h in sorted(mapping):
        text = mapping[h]
        rows.append(f"{h:08x}\t{escape_tsv(text)}\n")
        if not text:
            empty += 1
        if "\n" in text:
            multiline += 1
        if any(ord(c) > 127 for c in text):
            non_ascii += 1
        max_len = max(max_len, len(text))

    split = max(args.split_rows, 0)
    n_parts = 1 if split == 0 else (len(rows) + split - 1) // split
    paths = [args.out] if split == 0 else part_paths(args.out, n_parts)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    total_bytes = 0
    written_rows = 0
    for idx, path in enumerate(paths):
        lo = idx * split if split else 0
        hi = min((idx + 1) * split, len(rows)) if split else len(rows)
        header = [
            f"# ANWindonesia v1.2.1 translation dictionary (generated by export_loader_tsv.py)\n",
            f"# Part {idx + 1}/{n_parts} | Format: HASH_HEX<TAB>INDONESIAN_TEXT (escapes: \\\\ \\t \\n)\n",
        ]
        with path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.writelines(header)
            fh.writelines(rows[lo:hi])
        size = path.stat().st_size
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        part_rows = hi - lo
        total_bytes += size
        written_rows += part_rows
        print(f"part {idx + 1}/{n_parts}: {path.name}  rows={part_rows:,}  size={size:,}  sha256={digest}")

    print(f"source : {args.src} ({args.src.stat().st_size:,} bytes)")
    print(f"output : {len(paths)} file(s) under {args.out.parent} ({total_bytes:,} bytes total)")
    print(f"entries: {len(mapping):,} written={written_rows:,}  empty={empty}  multiline={multiline}  non_ascii={non_ascii}  max_chars={max_len}")
    print(f"hashes : {min(mapping):#010x} .. {max(mapping):#010x}")
    for h in sorted(mapping)[:2]:
        print(f"  {h:08x}\t{mapping[h][:60]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
