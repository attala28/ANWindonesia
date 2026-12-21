"""Open the NEWEST checkpoint JSON and build an EN-vs-ID comparison file.
Writes en_source\compare_latest_batch.md and prints a sample for chat."""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_api as t

res_dir = os.path.join(t.BASE, "en_source", "api_results", "qwen3.8-flash")
files = glob.glob(os.path.join(res_dir, "*.json"))
newest = max(files, key=os.path.getmtime)
j = json.load(open(newest, encoding="utf-8"))

trans = t.load_trans()
src = dict(trans)  # line_no -> EN text

got = {int(k): v for k, v in j["got"].items()}
flags = {int(k): v for k, v in j.get("flags", {}).items()}
lines = sorted(got)

out = os.path.join(t.BASE, "en_source", "compare_latest_batch.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("# Compare batch terbaru: original EN vs hasil %s\n\n" % j.get("model", "?"))
    f.write("File checkpoint: `%s` (start line_no %d, %d baris)\n\n"
            % (os.path.basename(newest), j["start"], len(lines)))
    for n in lines:
        f.write("## LINE %d\n" % n)
        f.write("- **EN**: %s\n" % src.get(n, "(tidak ada)").replace("\n", " "))
        f.write("- **ID**: %s\n" % got[n].replace("\n", " "))
        if n in flags:
            f.write("- **FLAG**: %s\n" % flags[n])
        f.write("\n")

print("newest file : %s" % os.path.basename(newest))
print("model       : %s" % j.get("model", "?"))
print("start       : %d | lines: %d | missing: %d | flags: %d"
      % (j["start"], len(lines), len(j.get("missing", [])), len(flags)))
print("written     : %s" % out)
print("\n--- sample 15 lines ---")
for n in lines[:15]:
    print("[%d] EN: %s" % (n, src.get(n, "?")[:150]))
    print("     ID: %s" % got[n][:150])