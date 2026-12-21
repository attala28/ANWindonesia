r"""Search the DLL bytes for English dump strings (is an English source embedded?)
and confirm Indonesian pool strings' locations."""
import os
import re

DLL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "container", "GTA6_container.dll")
with open(DLL, "rb") as f:
    data = f.read()
print("dll size:", len(data))

probes_en = [
    b"Stop your vehicle!",
    b"Hey! Eyes open!",
    b"Keep 'em contained",
    b"10-29 is in progress",
    b"That's the hotel over there",
    b"You got something you gotta say?",
]
probes_id = [
    "Jalang, kau punya kutu".encode("utf-8"),
    "Ini polisi! Keluar sekarang".encode("utf-8"),
    "Turkce".encode("utf-8", "ignore"),
]
probes_case = [b"TURKCE OYNA", b"OYNA"]

for name, probes in (("EN", probes_en), ("ID", probes_id), ("CASE", probes_case)):
    for p in probes:
        hits = [m.start() for m in re.finditer(re.escape(p), data)]
        print(f"{name} {p[:40]!r}: {len(hits)} hits" + (f" at {['%08x' % h for h in hits[:5]]}" if hits else ""))

# what lives between rsrc raw ptr 0x69A00 and pool start 0x945F3C? sample some regions
for region in (0x69A00, 0x80000, 0x100000, 0x200000, 0x3F2BBC, 0x600000, 0x945F3C):
    chunk = data[region:region + 64]
    printable = sum(1 for b in chunk if 32 <= b < 127)
    print("region %08x: printable %2d/64  %r" % (region, printable, chunk[:48]))
