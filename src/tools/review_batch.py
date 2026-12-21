"""Build a readable review page for checkpoints: EN source + ID translation.

Reads checkpoints (read-only, safe while a run is active), merges the English
source from worklist.tsv, and writes:
  - en_source\\review_latest_batch.html  (interactive review page)
  - en_source\\compare_latest_batch.md   (plain markdown of the newest batch)

Model filter: every checkpoint stores the model that produced it ("model").
Claude fallback outputs land in the same results folder with a claude-* model
value, so they can be shown/hidden separately from Qwen outputs.
"""
import bisect
import glob
import html
import json
import os
import re
import sys
import time

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
WL = os.path.join(BASE, "en_source", "worklist.tsv")
RES = os.path.join(BASE, "en_source", "api_results")
OUT_HTML = os.path.join(BASE, "en_source", "review_latest_batch.html")
OUT_MD = os.path.join(BASE, "en_source", "compare_latest_batch.md")
RECENT_N = 200          # batches available in the page's batch selector
MAX_MD_BATCHES = 20     # newest N batches written to the markdown file


def family(model):
    m = (model or "").lower()
    if any(k in m for k in ("claude", "haiku", "sonnet", "opus", "gpt")):
        return "claude"
    if "qwen" in m:
        return "qwen"
    if any(k in m for k in ("glm", "deepseek", "gemini")):
        return "other"
    if not m:
        return "unknown"
    return "other"


def load_source():
    """Return (sorted TRANS line_no list, {line_no: EN text})."""
    idx, src = [], {}
    with open(WL, encoding="utf-8") as f:
        for i, line in enumerate(f):
            p = line.rstrip("\n").split("\t")
            if p and p[0] == "TRANS" and len(p) > 5:
                idx.append(i)
                src[i] = p[5]
    return idx, src


def quick_model(path):
    try:
        with open(path, encoding="utf-8") as f:
            head = f.read(400)
        m = re.search(r'"model"\s*:\s*"([^"]*)"', head)
        return m.group(1) if m else ""
    except Exception:
        return ""


def collect():
    ckpts = []
    for path in glob.glob(os.path.join(RES, "*", "*.json")):
        ckpts.append({
            "path": path,
            "file": os.path.basename(path),
            "tag": os.path.basename(os.path.dirname(path)),
            "mtime": os.path.getmtime(path),
            "model": quick_model(path),
        })
    for c in ckpts:
        c["family"] = family(c["model"])
    ckpts.sort(key=lambda c: c["mtime"], reverse=True)
    return ckpts


def batch_lines(idx, start):
    """TRANS line numbers belonging to the batch that starts at `start`."""
    pos = bisect.bisect_left(idx, start)
    return idx[pos:pos + 100]


def build_recent(ckpts, idx, src):
    batches = []
    for c in ckpts[:RECENT_N]:
        try:
            j = json.load(open(c["path"], encoding="utf-8"))
        except Exception:
            continue
        got = {int(k): v for k, v in j.get("got", {}).items()}
        flags = {int(k): v for k, v in j.get("flags", {}).items()}
        start = int(j.get("start", 0))
        model = j.get("model", c["model"]) or ""
        members = batch_lines(idx, start)
        if not members:
            members = sorted(got)
        lines = []
        for n in members:
            lines.append({
                "n": n,
                "en": src.get(n, ""),
                "id": got.get(n),
                "flag": flags.get(n, ""),
            })
        # include any got keys outside the computed window (safety)
        seen = set(members)
        for n in sorted(got):
            if n not in seen:
                lines.append({"n": n, "en": src.get(n, ""), "id": got[n],
                              "flag": flags.get(n, "")})
        lines.sort(key=lambda x: x["n"])
        missing = [x["n"] for x in lines if x["id"] is None]
        batches.append({
            "file": c["file"],
            "tag": c["tag"],
            "raw": "api_results/%s/%s" % (c["tag"], c["file"]),
            "start": start,
            "model": model or "(model field kosong)",
            "family": family(model),
            "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(c["mtime"])),
            "done": len(got),
            "expected": len(members),
            "missing": missing,
            "nflags": sum(1 for x in lines if x["flag"]),
            "lines": lines,
        })
    return batches


def write_md(batches):
    with open(OUT_MD, "w", encoding="utf-8") as f:
        for bi, b in enumerate(batches[:MAX_MD_BATCHES]):
            if bi:
                f.write("\n---\n\n")
            f.write("# Compare batch: original EN vs hasil %s\n\n" % b["model"])
            f.write("File checkpoint: `%s` (start line_no %d, %d/%d baris, %d flag, %d missing)\n\n"
                    % (b["file"], b["start"], b["done"], b["expected"], b["nflags"],
                       len(b["missing"])))
            for x in b["lines"]:
                f.write("## LINE %d\n" % x["n"])
                f.write("- **EN**: %s\n" % x["en"].replace("\n", " "))
                if x["id"] is None:
                    f.write("- **ID**: (MISSING - belum diterjemahkan)\n")
                else:
                    f.write("- **ID**: %s\n" % x["id"].replace("\n", " "))
                if x["flag"]:
                    f.write("- **FLAG**: %s\n" % x["flag"].replace("\n", " "))
                f.write("\n")


def write_html(batches, summary):
    data = {"batches": batches, "summary": summary}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = r"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Review terjemahan GTA 6 - EN vs ID</title>
<style>
:root{
  --bg:#0f1115; --panel:#171a21; --panel2:#1e222b; --line:#2a2f3a;
  --tx:#e6e9ef; --mut:#9aa3b2; --en:#9cc4ff; --id:#f5c97a; --ok:#3ddc97;
  --warn:#ffb454; --bad:#ff6b6b; --accent:#ff8a3d;
}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--tx);
  font:15px/1.55 "Segoe UI",system-ui,-apple-system,sans-serif}
header{position:sticky;top:0;z-index:10;background:rgba(15,17,21,.96);
  backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding:12px 18px}
h1{font-size:17px;margin:0 0 8px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
h1 .sub{color:var(--mut);font-weight:400;font-size:13px}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
select,input[type=search]{background:var(--panel2);color:var(--tx);border:1px solid var(--line);
  border-radius:8px;padding:7px 10px;font:inherit;font-size:13px}
input[type=search]{flex:1;min-width:180px;max-width:340px}
select{max-width:420px}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);
  background:var(--panel2);border-radius:999px;padding:5px 11px;font-size:12.5px;cursor:pointer;user-select:none}
.chip input{accent-color:var(--accent);margin:0}
.chip.qwen{color:#7fd1ff}.chip.claude{color:#ffb454}.chip.unknown{color:#c7a6ff}
.chip .cnt{color:var(--mut)}
.btn{background:var(--panel2);color:var(--tx);border:1px solid var(--line);border-radius:8px;
  padding:7px 11px;font:inherit;font-size:12.5px;cursor:pointer}
.btn:hover{border-color:var(--accent)}
.meta{color:var(--mut);font-size:12.5px;margin-top:8px;display:flex;gap:14px;flex-wrap:wrap}
.meta b{color:var(--tx);font-weight:600}
.meta a{color:var(--accent);text-decoration:none}
main{max-width:1080px;margin:0 auto;padding:16px 18px 60px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;
  padding:12px 14px;margin:10px 0;display:grid;grid-template-columns:34px 1fr;gap:10px}
.card.reviewed{opacity:.45}
.card.reviewed .id{text-decoration:line-through}
.card.hidden{display:none}
.chk{width:26px;height:26px;border-radius:7px;border:1px solid var(--line);background:var(--panel2);
  color:var(--ok);cursor:pointer;font-size:15px;line-height:1;margin-top:2px}
.chk.on{background:rgba(61,220,151,.15);border-color:var(--ok)}
.body{min-width:0}
.top{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:4px}
.ln{font:600 12px/1 ui-monospace,Consolas,monospace;color:var(--mut);
  background:var(--panel2);border:1px solid var(--line);padding:4px 7px;border-radius:6px}
.badge{font-size:11px;font-weight:600;padding:3px 8px;border-radius:999px;letter-spacing:.02em}
.badge.qwen{background:rgba(127,209,255,.12);color:#7fd1ff}
.badge.claude{background:rgba(255,180,84,.14);color:#ffb454}
.badge.unknown{background:rgba(199,166,255,.13);color:#c7a6ff}
.badge.other{background:rgba(255,255,255,.08);color:#cbd5e1}
.badge.flag{background:rgba(255,107,107,.15);color:var(--bad)}
.lbl{font-size:10.5px;font-weight:700;letter-spacing:.08em;color:var(--mut);margin-right:6px;vertical-align:1px}
.en{color:var(--en)}
.id{color:var(--id);margin-top:2px}
.miss{color:var(--bad);font-weight:600}
.flagtxt{color:var(--bad);font-size:12.5px;margin-top:5px}
.empty{color:var(--mut);text-align:center;padding:40px 10px}
@media (max-width:640px){header{padding:10px}main{padding:10px}
  .card{grid-template-columns:30px 1fr;padding:10px}}
</style>
</head>
<body>
<header>
  <h1>Review terjemahan GTA 6 <span class="sub">EN asli vs hasil Indonesia &middot; checkpoint JSON</span></h1>
  <div class="controls">
    <select id="batchSel" title="Pilih batch (checkpoint)"></select>
    <div class="chips" id="modelChips"></div>
    <input id="q" type="search" placeholder="Cari kata di EN / ID / line no...">
    <label class="chip"><input type="checkbox" id="onlyFlag"> hanya FLAG</label>
    <label class="chip"><input type="checkbox" id="hideReviewed"> sembunyikan yg sudah OK</label>
    <button class="btn" id="markAll">Tandai semua OK</button>
    <button class="btn" id="clearAll">Reset OK</button>
  </div>
  <div class="meta" id="meta"></div>
</header>
<main>
  <div id="cards"></div>
  <div class="empty" id="empty" style="display:none">Tidak ada baris yang cocok dengan filter.</div>
</main>
<script>
const DATA = __PAYLOAD__;
const FAM_LABEL = {qwen:"Qwen", claude:"Claude", unknown:"Unknown / legacy", other:"Lain"};
const LS_KEY = "gta6_review_ok_v1";
let okSet = new Set();
try { okSet = new Set(JSON.parse(localStorage.getItem(LS_KEY) || "[]")); } catch(e) {}
const saveOK = () => { try { localStorage.setItem(LS_KEY, JSON.stringify([...okSet])); } catch(e) {} };

const $ = id => document.getElementById(id);
const batchSel = $("batchSel"), modelChips = $("modelChips"), cardsEl = $("cards"),
      metaEl = $("meta"), emptyEl = $("empty"), qEl = $("q"),
      onlyFlag = $("onlyFlag"), hideReviewed = $("hideReviewed");

// fill batch selector
DATA.batches.forEach((b, i) => {
  const o = document.createElement("option");
  const fam = FAM_LABEL[b.family] || b.family;
  o.value = i;
  o.textContent = `${b.file}  ·  ${b.mtime.slice(11,19)}  ·  ${fam}${b.model && b.family!=="unknown" ? " ("+b.model+")" : ""}  ·  ${b.done}/${b.expected} baris`
    + (b.nflags ? `  ·  ${b.nflags} flag` : "") + (b.missing.length ? `  ·  ${b.missing.length} missing` : "");
  batchSel.appendChild(o);
});
let cur = 0;
const modelOn = new Set(["qwen","claude","unknown","other"]);

function renderChips(){
  const b = DATA.batches[cur];
  const counts = {};
  b.lines.forEach(x => { counts[b.family] = (counts[b.family]||0)+1; });
  modelChips.innerHTML = "";
  const order = ["qwen","claude","unknown","other"];
  const totalBy = DATA.summary.byFamily;
  order.forEach(f => {
    if (!counts[f] && !totalBy[f]) return;
    const lab = document.createElement("label");
    lab.className = "chip " + f;
    const cb = document.createElement("input");
    cb.type = "checkbox"; cb.checked = modelOn.has(f); cb.dataset.fam = f;
    cb.addEventListener("change", () => { cb.checked ? modelOn.add(f) : modelOn.delete(f); render(); });
    const txt = document.createElement("span");
    txt.textContent = `${FAM_LABEL[f]} (batch ${counts[f]||0} · total ${totalBy[f]||0})`;
    lab.appendChild(cb); lab.appendChild(txt); modelChips.appendChild(lab);
  });
}

function render(){
  const b = DATA.batches[cur];
  const q = qEl.value.trim().toLowerCase();
  cardsEl.innerHTML = "";
  let shown = 0, okCount = 0;
  b.lines.forEach(x => {
    const key = b.file + ":" + x.n;
    const isOk = okSet.has(key);
    if (isOk) okCount++;
    let show = modelOn.has(b.family);
    if (onlyFlag.checked && !x.flag) show = false;
    if (hideReviewed.checked && isOk) show = false;
    if (q){
      const hay = (x.n + " " + x.en + " " + (x.id || "")).toLowerCase();
      if (!hay.includes(q)) show = false;
    }
    if (!show) return;
    shown++;
    const card = document.createElement("div");
    card.className = "card" + (isOk ? " reviewed" : "");
    card.dataset.line = x.n;

    const chk = document.createElement("button");
    chk.className = "chk" + (isOk ? " on" : "");
    chk.title = "Tandai sudah direview";
    chk.textContent = isOk ? "✓" : "";
    chk.addEventListener("click", () => {
      if (okSet.has(key)) okSet.delete(key); else okSet.add(key);
      saveOK(); render();
    });

    const body = document.createElement("div");
    body.className = "body";
    const top = document.createElement("div");
    top.className = "top";
    const ln = document.createElement("span"); ln.className = "ln"; ln.textContent = "LINE " + x.n;
    const badge = document.createElement("span");
    const fam = b.family;
    badge.className = "badge " + fam;
    badge.textContent = fam === "unknown" ? "model ?" : (b.model || fam);
    if (b.model && fam !== "unknown") badge.title = b.model;
    top.appendChild(ln); top.appendChild(badge);
    if (x.flag){ const fb = document.createElement("span"); fb.className="badge flag"; fb.textContent="FLAG"; top.appendChild(fb); }
    if (x.id === null){ const mb = document.createElement("span"); mb.className="badge flag"; mb.textContent="MISSING"; top.appendChild(mb); }

    const en = document.createElement("div"); en.className = "en";
    const enL = document.createElement("span"); enL.className="lbl"; enL.textContent="EN";
    en.appendChild(enL); en.appendChild(document.createTextNode(x.en.replace(/\n/g," ")));

    const id = document.createElement("div"); id.className = "id";
    const idL = document.createElement("span"); idL.className="lbl"; idL.textContent="ID";
    id.appendChild(idL);
    if (x.id === null) { const s=document.createElement("span"); s.className="miss"; s.textContent="(MISSING — belum diterjemahkan)"; id.appendChild(s); }
    else id.appendChild(document.createTextNode(x.id.replace(/\n/g," ")));

    body.appendChild(top); body.appendChild(en); body.appendChild(id);
    if (x.flag){ const fl = document.createElement("div"); fl.className="flagtxt"; fl.textContent = "FLAG: " + x.flag; body.appendChild(fl); }

    card.appendChild(chk); card.appendChild(body);
    cardsEl.appendChild(card);
  });

  // counters
  const byFam = {};
  b.lines.forEach(x => { byFam[b.family] = (byFam[b.family]||0)+1; });
  metaEl.innerHTML = "";
  const add = (label, val) => {
    const s = document.createElement("span");
    s.append(label + ": ");
    const bb = document.createElement("b"); bb.textContent = val; s.appendChild(bb);
    metaEl.appendChild(s);
  };
  add("File", b.file);
  add("Model", b.model);
  add("Tampil", `${shown} / ${b.expected}`);
  add("Flag", b.nflags);
  add("Missing", b.missing.length);
  add("OK", `${okCount} / ${b.expected}`);
  const a = document.createElement("a");
  a.href = b.raw; a.target = "_blank"; a.textContent = "buka JSON mentah";
  metaEl.appendChild(a);
  emptyEl.style.display = shown ? "none" : "block";
}

batchSel.addEventListener("change", () => { cur = +batchSel.value; renderChips(); render(); });
qEl.addEventListener("input", render);
onlyFlag.addEventListener("change", render);
hideReviewed.addEventListener("change", render);
$("markAll").addEventListener("click", () => {
  const b = DATA.batches[cur];
  b.lines.forEach(x => okSet.add(b.file + ":" + x.n));
  saveOK(); render();
});
$("clearAll").addEventListener("click", () => {
  const b = DATA.batches[cur];
  b.lines.forEach(x => okSet.delete(b.file + ":" + x.n));
  saveOK(); render();
});

// summary line in header title
(function(){
  const s = DATA.summary;
  const t = document.createElement("span");
  t.className = "sub";
  t.textContent = `· ${s.totalBatches} batch total · ${s.byFamily.qwen||0} Qwen · ${s.byFamily.claude||0} Claude`
    + (s.byFamily.unknown ? ` · ${s.byFamily.unknown} legacy (model kosong)` : "")
    + (s.byFamily.other ? ` · ${s.byFamily.other} lain` : "");
  document.querySelector("h1").appendChild(t);
})();

renderChips();
render();
</script>
</body>
</html>
"""
    page = page.replace("__PAYLOAD__", payload)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)


def main():
    t0 = time.time()
    idx, src = load_source()
    ckpts = collect()
    batches = build_recent(ckpts, idx, src)
    if not batches:
        print("no checkpoints found in %s" % RES)
        sys.exit(1)
    by_fam = {}
    for c in ckpts:
        by_fam[c["family"]] = by_fam.get(c["family"], 0) + 1
    summary = {
        "totalBatches": len(ckpts),
        "byFamily": by_fam,
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "worklistLines": len(idx),
    }
    write_html(batches, summary)
    write_md(batches)
    b = batches[0]
    print("newest checkpoint : %s (%s)" % (b["file"], b["model"]))
    print("start=%d | %d/%d lines | flags=%d | missing=%d"
          % (b["start"], b["done"], b["expected"], b["nflags"], len(b["missing"])))
    print("total checkpoints : %d | by family: %s" % (len(ckpts), by_fam))
    print("batches in page   : %d (newest %d)" % (len(batches), RECENT_N))
    print("html              : %s (%.1f KB)" % (OUT_HTML, os.path.getsize(OUT_HTML) / 1024))
    print("md                : %s" % OUT_MD)
    print("built in %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
