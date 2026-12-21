r"""Deterministic QA scanner for en_source checkpoints (read-only, no API).

Scans every checkpoint JSON in en_source\api_results\qwen3.8-flash, compares each
translation against its English source in worklist.tsv, and writes:
  en_source\qa_report\summary.txt
  en_source\qa_report\findings.tsv   (one row per flagged line)

Categories:
  HARD (objective, should be fixed automatically):
    missing_line, marker_mismatch, identical_en
  SPECIFIC (known error patterns from ERROR_LOG):
    in_spanish_identical, hey_hey_heh, interjection_changed, inside_you_is_perut
  SOFT (heuristic candidates for automated/local review):
    model_flag, english_residue, too_short, too_long, sarcasm_phrase
"""
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WL = os.path.join(BASE, "en_source", "worklist.tsv")
RES = os.path.join(BASE, "en_source", "api_results")
OUT_DIR = os.path.join(BASE, "en_source", "qa_report")

MARKER_RE = re.compile(r"~[^~\s]+~")
ALPHA_RE = re.compile(r"[A-Za-z]")
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
INTERJ = ("ugh", "urgh", "uh", "um", "hmm", "hm", "eh", "huh", "mm", "ow", "oof",
          "argh", "pfft", "tch", "agh", "mhm", "mhm-mhm", "ooh", "ouch")
INTERJ_RE = re.compile(r"(?i)(?<![A-Za-z])(" + "|".join(re.escape(x) for x in INTERJ) + r")(?![A-Za-z])")
HEY_HEY_RE = re.compile(r"(?i)\bhey\b[^A-Za-z]{0,6}\bhey\b")
HEH_RE = re.compile(r"(?i)\bheh\b")
HEI_RE = re.compile(r"(?i)\b(hei|hey|woy)\b")
EN_WORDS = {
    "the", "you", "your", "yours", "what", "that", "this", "with", "have", "are",
    "was", "were", "will", "would", "could", "should", "don't", "dont", "can't",
    "cant", "won't", "wont", "ain't", "aint", "gonna", "wanna", "gotta", "of",
    "and", "for", "from", "about", "they", "them", "she", "him", "her", "we",
    "be", "not", "there", "where", "who", "why", "how", "his", "its", "our",
}
SARCASM_RE = re.compile(
    r"(?i)\b(have fun with that|good luck with that|nice job|oh,?\s+sure|"
    r"yeah,?\s+right|what a surprise|big deal|whoopee|as if)\b")


def load_manifest(name):
    p = os.path.join(BASE, "en_source", name)
    if not os.path.exists(p):
        return set()
    out = set()
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                out.add(line)
    return out


def load_src():
    src = {}
    with open(WL, encoding="utf-8") as f:
        for i, line in enumerate(f):
            p = line.rstrip("\n").split("\t")
            if p and p[0] == "TRANS" and len(p) > 5:
                src[i] = p[5]
    return src


def strip_markers(s):
    return MARKER_RE.sub(" ", s)


def source_after_spanish_prefix(en):
    return re.sub(r"(?i)^in spanish:\s*", "", en.strip())


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = load_src()
    v1 = load_manifest("prompt_v1_batches.txt")
    v2 = load_manifest("prompt_v2_batches.txt")
    v3 = load_manifest("prompt_v3_batches.txt")
    low = load_manifest("low_effort_batches.txt")

    files = sorted(glob.glob(os.path.join(RES, "*", "*.json")))
    total_lines = 0
    cp_bad = []
    findings = []
    findings_by_cat = Counter()
    by_prompt = defaultdict(Counter)
    by_model = defaultdict(Counter)
    prompt_lines = Counter()
    model_lines = Counter()
    flagged_lines = set()

    def add(n, cat, severity, en, idt, flag, meta, fp):
        findings.append((fp, n, cat, severity, meta.get("model", ""), meta.get("version", ""),
                         meta.get("effort", ""), flag, en, idt))
        findings_by_cat[cat] += 1
        by_prompt[meta.get("version", "")][cat] += 1
        by_model[meta.get("model", "")][cat] += 1

    for fp in files:
        fn = os.path.basename(fp)
        try:
            j = json.load(open(fp, encoding="utf-8"))
        except Exception as e:
            cp_bad.append((fn, str(e)[:100]))
            continue
        model = (j.get("model") or "legacy").lower()
        ver = "v1" if fn in v1 else ("v2" if fn in v2 else ("v3" if fn in v3 else "v4"))
        eff = "low" if fn in low else "medium"
        meta = {"model": model, "version": ver, "effort": eff}
        got = j.get("got", {})
        flags = j.get("flags", {})
        missing = j.get("missing", [])
        total_lines += len(got) + len(missing)
        prompt_lines[ver] += len(got) + len(missing)
        model_lines[model] += len(got) + len(missing)

        for n_s in missing:
            n = int(n_s)
            add(n, "missing_line", "HARD", src.get(n, ""), "", "", meta, fn)

        for k, idt in got.items():
            n = int(k)
            en = src.get(n, "")
            en_n = norm(en)
            id_n = norm(idt)
            # model flag
            if flags.get(k):
                add(n, "model_flag", "SOFT", en, idt, str(flags[k]), meta, fn)
            # marker integrity
            if sorted(MARKER_RE.findall(en)) != sorted(MARKER_RE.findall(idt)):
                add(n, "marker_mismatch", "HARD", en, idt, "", meta, fn)
            # identical to EN
            is_identical = bool(en_n) and en_n == id_n and bool(re.search(r"[A-Za-z]{4,}", en_n))
            if is_identical:
                if re.match(r"(?i)^in spanish:", en_n):
                    add(n, "in_spanish_identical", "SPECIFIC", en, idt, "", meta, fn)
                else:
                    add(n, "identical_en", "HARD", en, idt, "", meta, fn)
            # hey..hey -> heh
            if HEY_HEY_RE.search(en) and HEH_RE.search(idt) and not HEI_RE.search(idt):
                add(n, "hey_hey_heh", "SPECIFIC", en, idt, "", meta, fn)
            # interjection changed
            inter = INTERJ_RE.findall(en)
            if inter:
                low_id = idt.lower()
                if not any(w.lower() in low_id for w in inter):
                    add(n, "interjection_changed", "SOFT", en, idt,
                        "src=" + ",".join(sorted(set(w.lower() for w in inter))), meta, fn)
            # inside you -> isi perut
            if re.search(r"(?i)\binside you\b", en) and "isi perut" in idt.lower():
                add(n, "inside_you_is_perut", "SPECIFIC", en, idt, "", meta, fn)
            # English residue (strip markers + In Spanish prefix)
            body = strip_markers(idt)
            body = re.sub(r"(?i)^in spanish:\s*", "", body.strip())
            etoks = set(w.lower() for w in WORD_RE.findall(body))
            hits = sorted(etoks & EN_WORDS)
            if len(hits) >= 2:
                add(n, "english_residue", "SOFT", en, idt,
                    "hits=" + ",".join(hits), meta, fn)
            # length anomalies
            if len(en) >= 20 and len(idt) < 0.35 * len(en) and len(WORD_RE.findall(en)) >= 4:
                add(n, "too_short", "SOFT", en, idt,
                    "len %d->%d" % (len(en), len(idt)), meta, fn)
            if len(en) >= 15 and len(idt) > 2.5 * len(en):
                add(n, "too_long", "SOFT", en, idt,
                    "len %d->%d" % (len(en), len(idt)), meta, fn)
            # sarcasm phrases
            if SARCASM_RE.search(en):
                add(n, "sarcasm_phrase", "SOFT", en, idt, "", meta, fn)
            if flags.get(k) or is_identical:
                flagged_lines.add(n)

    # write findings
    fpath = os.path.join(OUT_DIR, "findings.tsv")
    with open(fpath, "w", encoding="utf-8") as f:
        f.write("line\tcategory\tseverity\tmodel\tprompt\teffort\tmeta\tflag\tenglish\tindonesian\tcheckpoint\n")
        for row in findings:
            fn, n, cat, sev, model, ver, eff, flag, en, idt = row
            f.write("\t".join([
                str(n), cat, sev, model, ver, eff,
                "", str(flag).replace("\t", " ").replace("\n", " "),
                en.replace("\t", " ").replace("\n", " "),
                idt.replace("\t", " ").replace("\n", " "),
                fn,
            ]) + "\n")

    lines = []
    lines.append("QA SCAN REPORT (read-only) — %d checkpoints, %d lines" % (len(files) - len(cp_bad), total_lines))
    lines.append("bad checkpoint JSONs: %d" % len(cp_bad))
    for b in cp_bad[:10]:
        lines.append("  BAD %s: %s" % b)
    lines.append("")
    lines.append("Lines by prompt version: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(prompt_lines.items())))
    lines.append("Lines by model: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(model_lines.items())))
    lines.append("")
    lines.append("Findings per category:")
    sev_map = {}
    for _, _, cat, sev, *_ in findings:
        sev_map[cat] = sev
    for cat, cnt in sorted(findings_by_cat.items(), key=lambda x: (-x[1], x[0])):
        lines.append("  %-22s %-8s %6d   (%.2f%% of lines)" % (cat, sev_map[cat], cnt, 100.0 * cnt / max(1, total_lines)))
    lines.append("")
    hard = sum(findings_by_cat[c] for c in ("missing_line", "marker_mismatch", "identical_en"))
    spec = sum(findings_by_cat[c] for c in ("in_spanish_identical", "hey_hey_heh", "inside_you_is_perut"))
    soft_known = findings_by_cat["model_flag"] + findings_by_cat["interjection_changed"]
    soft_heur = total_lines and 0
    lines.append("Severity totals: HARD=%d  SPECIFIC=%d  model_flag=%d  interjection_changed=%d"
                 % (hard, spec, findings_by_cat["model_flag"], findings_by_cat["interjection_changed"]))
    lines.append("")
    lines.append("Per prompt version:")
    all_cats = sorted(findings_by_cat)
    for ver in sorted(prompt_lines):
        c = by_prompt[ver]
        tot = sum(c.values())
        lines.append("  %s (%d lines): %d findings — %s" % (
            ver, prompt_lines[ver], tot,
            ", ".join("%s=%d" % (k, c[k]) for k in all_cats if c[k])))
    lines.append("")
    lines.append("Per model:")
    for m in sorted(model_lines):
        c = by_model[m]
        lines.append("  %s (%d lines): %d findings — %s" % (
            m, model_lines[m], sum(c.values()),
            ", ".join("%s=%d" % (k, c[k]) for k in all_cats if c[k])))
    lines.append("")
    # distinct lines needing action (HARD + SPECIFIC)
    action_lines = set()
    for fn, n, cat, sev, *_ in findings:
        if sev == "HARD" or sev == "SPECIFIC":
            action_lines.add(n)
    nbatch = (len(action_lines) + 99) // 100
    lines.append("Distinct lines HARD+SPECIFIC: %d  -> packed 100/batch: %d batches (~$%.2f at $0.0041/batch medium)"
                 % (len(action_lines), nbatch, nbatch * 0.0041))
    soft_lines = set()
    for fn, n, cat, sev, *_ in findings:
        if sev == "SOFT" and cat in ("model_flag", "interjection_changed"):
            soft_lines.add(n)
    nbatch2 = (len(soft_lines) + 99) // 100
    lines.append("Distinct lines model_flag+interjection_changed: %d -> packed 100/batch: %d batches (~$%.2f)"
                 % (len(soft_lines), nbatch2, nbatch2 * 0.0041))
    open(os.path.join(OUT_DIR, "summary.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("\nWrote:", os.path.join(OUT_DIR, "summary.txt"))
    print("Wrote:", fpath)


if __name__ == "__main__":
    main()
