"""Extract the localization text pool from GTA6_container.dll.

Usage: python extract_text.py
Output: ../container_text.txt  (one string per line: <file offset>: <text>)

Key facts (see ../HANDOFF.md):
  - DLL is NOT encrypted; text lives as NUL-terminated strings in the .rsrc section.
  - Text pool: file offsets 0x945f3c .. ~0x20d4200 (auto-detected below).
  - Index tables (not needed for plain text extraction):
      table1: 0x3f2bbc..0x945f3c  16-byte entries [int32 A, int32 0, uint32 poolOff, uint32 spanLen]
      table2: 0x100000..0x3f2bbc  16-byte entries [uint32 0, uint32 poolRelOff, uint32 len, uint32 Z]
              (poolRelOff is relative to pool start 0x945f3c)
"""
import os

DLL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "container", "GTA6_container.dll")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "container_text.txt")

POOL_START = 0x945F3C  # first NUL-terminated Indonesian string

def is_text_byte(b):
    # strict: printable ASCII + NUL only (Indonesian text is ASCII; high bytes
    # would mean binary data or font tables, not dialogue)
    return 0x20 <= b <= 0x7E or b == 0

def find_pool_end(data, start_guess=0x20D0000, limit=0x2340000):
    """Find the last 256B window that is >=95% strict text, scanning forward."""
    off = start_guess
    best = None
    while off < limit:
        chunk = data[off:off + 256]
        if len(chunk) < 256:
            break
        good = sum(1 for b in chunk if is_text_byte(b))
        if good / 256 >= 0.95:
            best = off + 256
        elif best is not None and off >= best + 0x2000:
            break  # binary gap longer than 8KB after last text -> stop
        off += 256
    return best or start_guess

def main():
    data = open(DLL, "rb").read()
    # Verified boundary: last dialogue string is "Kau mau coba minta maaf?" @0x20d42cc;
    # from 0x20d42e5 on it's binary (PNG images etc.).
    pool_end = 0x20D42E5
    print(f"pool: 0x{POOL_START:x} .. 0x{pool_end:x} ({pool_end - POOL_START} bytes)")

    count = 0
    total = 0
    with open(OUT, "w", encoding="utf-8", errors="replace") as f:
        f.write("# Extracted from GTA6_container.dll (.rsrc text pool)\n")
        f.write(f"# pool file offsets: 0x{POOL_START:x} - 0x{pool_end:x}\n")
        f.write("# format: <file offset in dll>: <text>\n")
        pos = POOL_START
        while pos < pool_end:
            z = data.find(b"\x00", pos, pool_end)
            if z == -1:
                z = pool_end
            s = data[pos:z]
            if len(s) >= 2:
                try:
                    txt = s.decode("utf-8")
                except UnicodeDecodeError:
                    txt = s.decode("latin-1")
                f.write(f"{pos:08x}: {txt}\n")
                count += 1
                total += len(s)
            pos = z + 1
    print(f"extracted {count} strings, {total} bytes -> {os.path.normpath(OUT)}")

if __name__ == "__main__":
    main()
