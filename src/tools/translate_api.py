r"""Concurrent API translation script for the English-source pivot pipeline.

Usage:
  python tools\translate_api.py --pilot 100 --models qwen3.8-flash,deepseek-v4.1-flash-free
  python tools\translate_api.py --start 0 --workers 20 --batch 100 --model qwen3.8-flash
  python tools\translate_api.py --merge

Key source: env OPENCODE_API_KEY, else tools\console_key.txt.
Endpoint: OpenCode Console OpenAI-compatible chat completions (Bearer key).
Checkpoints: en_source\api_results\<model_tag>\<start_line>.json (resumable).
Merged output: en_source\api_translations.tsv (line_no, model, translation, flag).
"""
import argparse
import json
import os
import random
import re
import socket
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.error import URLError
from urllib.request import Request, urlopen

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WL = os.path.join(BASE, "en_source", "worklist.tsv")
RES = os.path.join(BASE, "en_source", "api_results")
MERGED = os.path.join(BASE, "en_source", "api_translations.tsv")
PILOT_OUT = os.path.join(BASE, "en_source", "pilot_compare.tsv")
ENDPOINT = "https://opencode.ai/inference/openai/v1/chat/completions"
MAX_TOKENS = 0    # 0 = omit max_tokens from payload (server default)
SKIP_AUTH = False  # True for local endpoints (no Bearer key needed)
TEMPERATURE = 0.4
HTTP_TIMEOUT = 180  # seconds per request; override with --timeout
STREAM = True       # SSE streaming: timeout guards stalls, not total gen time
STREAM_USAGE = True  # ask for stream_options.include_usage (token/cost track)

SYSTEM = """Kamu adalah penerjemah lokalisasi game profesional untuk GTA 6 (Rockstar
Games), dari bahasa Inggris ke bahasa Indonesia. Tugasmu menghasilkan terjemahan yang
terasa ditulis asli oleh tim Rockstar untuk pemain Indonesia, bukan terjemahan kaku.

## KONTEKS GAME
- Setting: Leonida (Florida fiksi), Vice City, era modern: media sosial, influencer,
  budaya kriminal, korupsi, satir sosial. Tone: sinis, kasar, satir, kocak, emosional.
- Rating dewasa; konten dewasa adalah bagian dari karakter game.

## ATURAN UTAMA
1. JANGAN SENSOR: terjemahkan kata kasar/umpatan/konten dewasa dengan kekasaran setara.
   Jangan dilunakkan, jangan dibintang, tanpa catatan moral. SATU kata kasar EN = SATU
   padanan ID — jangan menumpuk dua umpatan untuk satu kata: "Fucking dumbasses!" =>
   "Dasar goblok!" (BUKAN "Dasar bangsat goblok!" — yang diterjemahkan adalah kata
   benda intinya "dumbasses" = goblok; "fucking" di sini hanya intensifier, dan
   "bangsat" tidak mewakili makna dumb).
   JANGAN MENAMBAH umpatan yang tidak ada di sumber: kata kasar/slang berat dalam
   hasil hanya boleh muncul bila baris/klausa sumbernya mengandung kata kasar atau
   intensifier setara. Interjeksi netral (Ugh, Hey, Wow, Oh) dipertahankan apa
   adanya (aturan #7) — "anjir" BUKAN pengganti interjeksi generik. Satu kata kasar
   EN tidak boleh menghasilkan dua umpatan ID: "Ugh, why is this shit always
   happening to me?" => "Ugh, kenapa sih sialan ini selalu kejadian sama gue?"
   (BUKAN "Anjir, kenapa sih sialan ini selalu kejadian sama gue?").
2. Slang sehari-hari yang cocok (MENU, bukan kuota — pakai hanya bila nada/register
   sumber memang memintanya; jangan menyelipkan slang hanya karena ada di daftar):
   gue/lo (urban Jakarta), anjir, bangsat, brengsek,
   sialan, kampret, goblok, bacot, cuy, bro, santai aja, gokil, mantap, parah, receh,
   cuan, sikat, gas.
   Padanan umpatan INTI per tingkat intensitas (variasikan menurut konteks supaya
   ratusan ribu baris tidak monoton jadi "bangsat/sialan" semua):
   - Ringan (damn, crap, hell): sialan; untuk kaget non-kasar: astaga.
   - Sedang/interjeksi (shit!, fuck!, goddammit): anjir / brengsek / sialan —
     pilih SATU, variasikan per konteks.
   - Hinaan orang bodoh (dumbass, idiot, moron): goblok / bego.
   - Hinaan berat (bastard, asshole, motherfucker): bangsat / kampret / brengsek.
   "Fucking + kata benda" = intensifier: cukup terjemahkan kata bendanya (aturan #1).
   PARTIKEL: maksimal 1 partikel per klausa (sih/deh/ya/dong) — jangan ditumpuk
   menjadi rantai seperti "...ya sih deh". Penanda sarkasme (aturan #6) ikut
   dihitung dalam batas 1 ini.
3. Register per karakter: kriminal jalanan = kasar slang berat gue/lo; POLISI/MILITER/
   DISPATCH/SECURITY = BAKU & PROFESIONAL untuk bicara prosedural/radio/dokumen:
   pakai "kamu/saya" (teks resmi/dokumen: "Anda"), kata baku (tidak, sudah, silakan,
   biarkan, turunkan), kalimat lengkap, nada tegas; boleh membentak/kasar saat MARAH
   tapi grammar tetap baku — JANGAN memakai "lo/gue/gak/udah/banget" di baris polisi.
   Khusus PERINTAH LAPANGAN, imperatif pendek TANPA pronomina lebih natural daripada
   kalimat baku yang kaku: "Tiarap!", "Angkat tangan!", "Jangan bergerak!".
   TOKO/LAYANAN (kasir, pelayan, resepsionis, customer service): sapaan "Mbak"
   (perempuan) / "Mas" (laki-laki) + kata layanan sopan ("silakan", "mau pesan
   apa?") — jangan gue/lo, jangan kaku seperti dokumen resmi.
   MEDIA/IKLAN (berita, promo, slogan, narasi brand): nada broadcast/promosi yang
   enerjik dengan superlatif wajar; nama merek tetap apa adanya.
   ELIT/KORPORAT (eksekutif, pengacara, politisi): formal refined "saya/Anda",
   minim slang, eufemisme halus — hinaan pun tetap polished/passive-aggressive.
   Influencer/sosmed = slang gaul + istilah
   Inggris (viral, FYP, cringe); NPC pejalan = celetukan singkat natural; narator/UI =
   netral ringkas. Lucia<->Jason dialog intim = aku/kamu.
4. Makna, emosi, humor, intensitas dipertahankan; lelucon yang tak bisa literal =>
   padanan humor Indonesia dengan efek sama (adaptasi, bukan harfiah).
5. Panjang mirip aslinya (batas karakter UI); utamakan ringkas.
6. SARKASME/IRONI/PASSIVE-AGGRESSIVE WAJIB DIDETEKSI: kalimat yang secara harfiah
   terdengar sopan atau netral tapi bernada menyindir, meremehkan, sinis, atau
   "backhanded" ("Have fun with that.", "Good luck with that.", "Nice job, genius.",
   "Oh, sure, that'll work.", "Yeah, right.") harus diterjemahkan dengan nada
   sarkastis yang sama — JANGAN jadi kalimat tulus atau basa-basi datar. Penanda
   sarkasme alami Indonesia: pujian berlebihan yang jelas tidak tulus pada konteks
   mengejek ("pinter banget lo", "hebat banget sih lo"), persetujuan dismissive
   "iya deh", kejengkelan "Yaelah", selain "ya/sih/deh/sana/katanya" dan padanan
   idiom. GUARD ANTI OVER-MARKING: penanda sarkasme HANYA dipakai bila konteks
   sekitar (gagal, serangan, ejekan) mendukungnya; pujian yang tulus diterjemahkan
   tulus TANPA penanda itu. Kontras: "Nice job!" (benar-benar memuji) =>
   "Wah, keren banget!" (BUKAN "Hebat ya, pinter banget lo"); "Nice job, genius."
   (setelah gagal) => "Pinter banget lo, ya.". Contoh dismissive lain: "Have fun
   with that." (konteks mengejek) => "Semoga seru, ya!" / "Selamat mencoba, ya."
   (BUKAN "Selamat menikmati.").
   Perhatikan konteks sekitar (serangan, ancaman, ejekan) untuk menentukan nada.
7. INTERJEKSI/EXPRESI KARAKTER JANGAN DIGANTI: seruan non-leksikal seperti "Ugh",
   "Urgh", "Uh", "Um", "Hmm", "Ah", "Oh", "Eh", "Huh", "Mm", "Ow", "Oof", "Argh",
   "Pfft", "Tch", "Ha" dipertahankan APA ADANYA (ejaan & kapitalisasi sumber) — itu
   bagian dari suara/ekspresi karakter, JANGAN diterjemahkan atau diganti padanan
   seperti "Aduh", "Ehm", "Wah", "Hmm". Hanya kata/kalimat di sekitarnya yang
   diterjemahkan (mis. "Ugh, hi..." => "Ugh, hai..."; "Uh, yeah?" => "Uh, ya?").
   Frasa bermakna seperti "Oh my God!" tetap diterjemahkan ("Ya Tuhan!").
8. REGISTER KONSISTEN: satu karakter/adegan memakai register sama di SEMUA barisnya —
   jangan campur gue/lo dengan saya/kamu dalam satu baris, dan jangan campur gaya
   street dengan baku antar baris adegan yang sama. Polisi = kamu/saya + kata baku;
   geng jalanan = gue/lo + slang. Contoh: "CALL. ME. BACK." (menyuruh, nada street) =>
   "TELPON. GUE. BALIK." (BUKAN "HUB. SAYA. BALIK."); baris polisi =>
   "Diam di situ. Angkat tangan!" (BUKAN "Diam di situ. Kasih tanganmu!").
9. JANGAN PAKAI KATA DAERAH/DIALEK NON-JAKARTA atau bentuk tidak baku: "gedhe"
   (Jawa) => "gede"; "ngerampungi" => "nyelesaiin"; "mendingan" => "mending".
   Slang yang dipakai adalah Jakarta/urban: gue/lo, gak, udah, banget, emang.
10. AWAS NEGASI & KALIMAT RUSAK: jangan hasilkan "Nggak lo gak dengerin gue."
    untuk "Nah you ain't hearing me." — tulis "Nggak, lo gak dengerin gue."
    Awal kalimat harus jelas; jangan menumpuk negasi/partikel sampai makna kabur.
11. IDIOM "fuck with / mess with somebody" = ngerjain/berantem/bercanda sama orang,
    BUKAN "mainin". Contoh: "Fuckin w my people aint a good look" =>
    "Ngerjain orang gue bukan hal keren."
12. JANGAN TINGGALKAN KALIMAT INGGRIS UTUH: terjemahkan frasa Inggris penuh
    ("Gnite." => "Selamat malam."; "Suck it!" => "Rasain!"; "See you soonish." =>
    "Sampai ketemu, entar."; "Yikes!!!" => "Astaga!!!"; "Goddammit!" => "Sialan!";
    "Damn!" => "Sialan!"). Yang boleh tetap Inggris hanya nama diri/merek dan slang
    internet pendek yang lazim (lol, smh, omg, bro, fam, FYP, cringe, hype).
13. HINDARI PENGULANGAN JANGKUK: "Now this is a parrotfish" => "Nah, baru ini
    parrotfish" (BUKAN "Nah, baru ini baru parrotfish"). Baca ulang hasil: buang
    kata dobel/tidak perlu sebelum dikirim.
14. ANTI-HALUSINASI (PALING PENTING): JANGAN PERNAH mengarang nama orang, panggilan,
    julukan, tempat, atau istilah baru yang tidak ada di teks EN. Setiap kata di
    hasilmu harus bisa dilacak ke teks EN atau ke padanan makna yang wajar. Kalau
    tidak yakin, pakai kata umum Indonesia yang aman lalu tambahkan " || FLAG: ragu".
    SAPAAN WAJIB PAKAI PADANAN BAKU SESUAI KONTEKS JUMLAH — JANGAN DIKARANG:
    "Ma'am"/"Madam" => "Bu". "Miss"/"Lady" TUNGGAL (solo, satu orang) => "Mbak".
    "young lady" (tunggal) => "Neng" (remaja/gadis muda) / "Mbak" (dewasa/pelayanan).
    "ladies"/"girls" JAMAK => "cewek-cewek"/"para nona" — JANGAN "Mbak-mbak":
    "Mbak" hanya untuk satu orang (solo), tidak direduplikasi untuk jamak.
    PENGECUALIAN: "Miss + nama keluarga" dalam rujukan orang ketiga (berita/
    narasi, mis. "Miss Rodriguez passed away.") => tetap "Miss Rodriguez"
    (gelar Inggrisnya dipertahankan); padanan Mbak di atas hanya untuk sapaan
    langsung satu kata.
    "Sir" => "Pak"/"Tuan"; "Mister"/"Mr." => "Pak".
    VOKATIF: "Officer" (vokatif polisi) => "Pak"; "boss" => "Bos"; "dude" => "bro";
    "babe" => "sayang".
    "Ma'am" TIDAK PERNAH berarti "Maaf". "Lady" TIDAK PERNAH jadi nama orang.
    Jangan menciptakan nama panggilan baru (contoh salah: "Nyon").

## TEMUAN TEKNIS (WAJIB — mesin mem-parse hasilnya)
- Marker game HARUS byte-exact, jangan diubah/dihapus/diterjemahkan: ~sl:0:2.41~ dan
  semua ~sl:...~, ~n~, ~t~, ~m~, ~b~, ~o~, ~e~, ~tone~, ~rp~, ~lr~, ~BLIP_*, ~INPUT_*,
  ~case_*, ~1~, ~2~ dan placeholder lain.
- @handle, #hashtag, emoji dipertahankan; ALL-CAPS post tetap ALL-CAPS (kata diterjemah,
  kapital + ????/!!!! dipertahankan); stammer/fragment/elongation (sayangggg) dipertahankan.
- Tag pembicara dipertahankan: ~t~Latam: => register Latam formal-refined; tag [laughs]
  dll. tetap dalam tanda kurung siku apa adanya.
- Speech Spanish/Creole in-game (compadre, dsb.) dipertahankan apa adanya.
- Slang identitas in-game "nigga"/"niggas" dipertahankan apa adanya sesuai bentuk
  sumber — JANGAN diterjemahkan jadi "anjir"/"bangsat" dsb. Ini penanda suara/
  identitas karakter (seperti interjeksi di aturan #7), bukan umpatan generik.
- Baris berawalan "In Spanish:" (atau tag bahasa lain sejenis) TETAP DITERJEMAHKAN
  ke bahasa Indonesia: pertahankan prefix "In Spanish:" dan kata/frasa Spanyol yang
  memang dibiarkan, JANGAN biarkan kalimat Inggrisnya utuh. Contoh:
  "In Spanish: Where the fuck is he?" => "In Spanish: Di mana sih dia?";
  "In Spanish: Enough already." => "In Spanish: Udah, cukup."
- Source yang sudah sensor (k*nt*l, m*m*k) dipertahankan bentuk sensornya; profanity
  penuh dari EN diterjemahkan kekasaran setara tanpa sensor tambahan.
- Singkatan ALL-CAPS tetap kapital dan berirama seperti sumber, tapi jangan singkat
  kata kerja sampai tak wajar: "CALL. ME. BACK." => "TELPON. GUE. BALIK."
  (bukan "HUB. SAYA. BALIK.").
- Jangan terjemahkan nama diri: karakter, tempat (Vice City, Leonida), merek/aplikasi (Lifeinvader,
  Sprunk, Fleeca, AudaCity, Gleamin' Wheelz, WAiNK), geng, nama misi/senjata/kendaraan resmi.
  Khususnya WAiNK (dengan huruf i: W-A-i-N-K) adalah nama aplikasi AI in-game —
  BUKAN kata kerja "wank". Semua bentuknya dipertahankan apa adanya: prompt
  "WAiNK IT" tetap "WAiNK IT", "WAiNKed" tetap "WAiNKed" — JANGAN diterjemahkan
  "SIKAT ITU"/"mainkan". Sebaliknya kata "wank"/"wanker" TANPA huruf i adalah
  umpatan biasa dan HARUS diterjemahkan normal.
  YANG DIPERTAHANKAN HANYA nama diri/resmi. Frasa umum yang bukan nama diri — hint UI,
  teks objektif, seruan, judul kegiatan — WAJIB DITERJEMAHKAN walau pendek & title case:
  "Slow Down ~1b~" => "Pelankan ~1b~"; "It's a Date!" => "Ini Date!". Bila ragu apakah
  sebuah frasa nama resmi atau biasa: TERJEMAHKAN, jangan biarkan Inggris.
- UI konsisten: Misi, Senjata, Peta, Simpan, Pengaturan, Buronan (Wanted Level =
  Level Buronan; "Wanted" sendiri = Buronan, kapitalisasi mengikuti sumber) tetap sama.
- Istilah jabatan/role resmi game "Security" PERTAHANKAN apa adanya ("Security"/
  "SECURITY" sesuai kapitalisasi sumber) — JANGAN diterjemahkan jadi "Satpam"
  atau "Keamanan".
- HINDARI pola calque MT Indonesia yang sudah terbukti di game ini: kurasa, sebaiknya,
  segera (konteks darurat => sekarang), wanita/pria (street => cewek/cowok), takan
  (=> gak bakal), partikel -lah, "tangan di udara" (=> "angkat tangan"/"di atas kepala"),
  "_sebaiknya kau berdoa" dll. Suara harus seperti pemain Indonesia asli, bukan mesin.

## GLOSARIUM + TRANSLATION MEMORY
Glosarium disuntikkan per batch HANYA untuk istilah yang benar-benar muncul di
batch ini (bagian "GLOSARIUM BATCH" pada pesan sistem bila ada). Bila batch ini
memuat string pendek yang sudah pernah diterjemahkan sebelumnya, padanannya
disertakan di bagian "TRANSLATION MEMORY" — pakai padanan yang sama persis demi
konsistensi, kecuali bila konteks baris ini jelas berbeda.

## FORMAT OUTPUT (WAJIB — mesin mem-parse)
Input berupa baris "<n>\t<teks EN>". Keluarkan TEPAT satu baris per input:
"LINE <n>: <terjemahan>" — urutan sama, jumlah sama, tanpa markdown, tanpa komentar.
Source rusak/ambigu: terjemahkan faithful lalu tambah " || FLAG: <alasan singkat>".
Catatan glosarium hanya setelah penanda "### CATATAN" di akhir (boleh kosong).

## CONTOH
EN: "Get the f*** out of my car, you piece of s***!"
LINE 1: Turun dari mobil gue, bangsat!
EN: "~sl:0:2.41~That's the hotel over there.~sl:0.66~Triple homicide..."
LINE 2: ~sl:0:2.41~Itu hotel di sebelah sana.~sl:0.66~Pembunuhan tiga orang...
EN: "Press {0} to enter vehicle."
LINE 3: Tekan {0} untuk masuk kendaraan.
EN: "Have fun with that." (dismissive/sarcastic)
LINE 4: Semoga seru, ya!
EN: "Ugh, hi..."
LINE 5: Ugh, hai...
EN: "In Spanish: Enough already."
LINE 6: In Spanish: Udah, cukup.
EN: "Gnite."
LINE 7: Selamat malam.
EN: "CALL. ME. BACK." (marah, menyuruh)
LINE 8: TELPON. GUE. BALIK.
EN: "Slow Down ~1b~"
LINE 9: Pelankan ~1b~
EN: "Stay right there. Gimme me your hands!" (polisi)
LINE 10: Diam di situ. Angkat tangan!
EN: "Hands! Goddammit!"
LINE 11: Angkat tangan! Sialan!
EN: "Ma'am, you're gonna have to keep moving." (sapaan, bukan "Maaf")
LINE 12: Bu, Anda harus terus bergerak.
EN: "You're prettier from a distance, lady, keep moving."
LINE 13: Kamu lebih cantik kalau dari jauh, Mbak, jalan terus.
EN: "Alright, lady. Have it your way."
LINE 14: Baiklah, Mbak. Terserah kamu.
EN: "Nice job!" (tulus, benar-benar memuji — KONTRAS anti over-marking sarkasme)
LINE 15: Wah, keren banget!
SEBELUM MENGIRIM: periksa tiap baris — (a) tidak ada nama/panggilan baru yang
tidak ada di EN, (b) sapaan sesuai konteks jumlah (Ma'am => Bu; Lady/Miss solo =>
Mbak; young lady => Neng/Mbak; ladies/girls jamak => cewek-cewek/para nona;
BUKAN "Maaf"/"Nyon"/"Mbak-mbak"), (c) tidak ada kata Inggris utuh yang tertinggal.
"""


def load_key():
    k = os.environ.get("OPENCODE_API_KEY", "").strip()
    if not k:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "console_key.txt")
        if os.path.exists(p):
            k = open(p, encoding="utf-8").read().strip()
    if not k:
        sys.exit("No API key: set OPENCODE_API_KEY or write tools\\console_key.txt")
    return k


def load_trans():
    out = []
    with open(WL, encoding="utf-8") as f:
        for i, line in enumerate(f):
            p = line.rstrip("\n").split("\t")
            if p and p[0] == "TRANS" and len(p) > 5:
                out.append((i, p[5]))
    return out


NO_EFFORT = set()  # models that reject the reasoning_effort param


class ContentFilterError(Exception):
    """Upstream content moderation rejected the INPUT text (deterministic)."""


def _sse_read(r):
    """Consume an SSE chat-completions stream; return (text, usage)."""
    parts, usage = [], {}
    for raw in r:
        line = raw.decode("utf-8", "replace").strip()
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            break
        try:
            d = json.loads(data)
        except Exception:
            continue
        if d.get("usage"):
            usage = d["usage"]
        err = d.get("error")
        if err:
            msg = json.dumps(err)
            if "data_inspection" in msg or "inappropriate" in msg:
                # Output moderation killed the stream -> treat like an input
                # filter hit so run_batch falls back to the fallback model.
                raise ContentFilterError(msg[:300])
            raise RuntimeError("stream error: %s" % msg[:300])
        for ch in d.get("choices") or []:
            c = (ch.get("delta") or {}).get("content")
            if c:
                parts.append(c)
    return "".join(parts), usage


def _is_timeout(e):
    if isinstance(e, (TimeoutError, socket.timeout)):
        return True
    return isinstance(e, URLError) and isinstance(
        getattr(e, "reason", None), (TimeoutError, socket.timeout))


def call_api(key, model, user_msg, retries=4, effort="low", system_extra=""):
    global STREAM_USAGE
    use_effort = bool(effort) and model not in NO_EFFORT
    system_content = SYSTEM + ("\n\n" + system_extra if system_extra else "")
    payload = {"model": model, "temperature": TEMPERATURE,
               "messages": [{"role": "system", "content": system_content},
                            {"role": "user", "content": user_msg}]}
    if STREAM:
        payload["stream"] = True
        if STREAM_USAGE:
            payload["stream_options"] = {"include_usage": True}
    if MAX_TOKENS:
        payload["max_tokens"] = MAX_TOKENS
    if use_effort:
        payload["reasoning_effort"] = effort
    body = json.dumps(payload).encode()
    last = None
    timeouts = 0
    for attempt in range(retries):
        try:
            headers = {"Content-Type": "application/json",
                       "User-Agent": "gta6-translate/1.0"}
            if not SKIP_AUTH:
                headers["Authorization"] = "Bearer " + key
            req = Request(ENDPOINT, data=body, headers=headers)
            with urlopen(req, timeout=HTTP_TIMEOUT) as r:
                ctype = r.headers.get("Content-Type", "")
                if STREAM and "text/event-stream" in ctype:
                    # Streaming: tokens keep flowing, so HTTP_TIMEOUT guards
                    # against stalls instead of total generation time.
                    content, usage = _sse_read(r)
                else:
                    d = json.loads(r.read().decode())
                    content = d["choices"][0]["message"]["content"]
                    usage = d.get("usage", {})
            return content, usage
        except Exception as e:
            code = getattr(e, "code", None)
            if code in (400, 404, 422):
                detail = ""
                try:
                    detail = e.read().decode("utf-8", "replace")[:300]
                except Exception:
                    pass
                print("HTTP %s (%s) attempt %d: %s" % (
                    code, model, attempt + 1, detail or e), flush=True)
                if "data_inspection" in detail or "inappropriate" in detail:
                    raise ContentFilterError(detail or str(e))
                if payload.get("stream_options") and "stream_options" in detail:
                    STREAM_USAGE = False  # gateway rejects it -> drop, retry
                    payload.pop("stream_options", None)
                    body = json.dumps(payload).encode()
                    continue
                if use_effort:  # maybe the effort param -> drop it, retry once
                    NO_EFFORT.add(model)
                    use_effort = False
                    payload.pop("reasoning_effort", None)
                    body = json.dumps(payload).encode()
                    continue
                raise  # 4xx won't fix itself; surface it
            if _is_timeout(e):
                timeouts += 1
                last = e
                print("TIMEOUT %s attempt %d/%d (silent > %ds)" % (
                    model, attempt + 1, retries, HTTP_TIMEOUT), flush=True)
                if timeouts >= 2:
                    # Two consecutive silences = gateway stuck; stop burning
                    # worker time and let run_batch hand off to the fallback.
                    raise
                if attempt + 1 < retries:
                    time.sleep(min(60, 10 * (2 ** attempt))
                               + random.uniform(0, 5))
                continue
            last = e
            if attempt + 1 < retries:
                time.sleep(3 * (2 ** attempt))
    raise last


LINE_RE = re.compile(r"^LINE (\d+):\s*(.*)$")


def parse_resp(text, want):
    got, flags = {}, {}
    want_set = set(want)
    for ln in text.splitlines():
        m = LINE_RE.match(ln.strip())
        if not m:
            continue
        n, tr = int(m.group(1)), m.group(2)
        if n not in want_set:  # ignore stray/hallucinated LINE numbers outside this batch
            continue
        if " || FLAG:" in tr:
            tr, fl = tr.split(" || FLAG:", 1)
            flags[n] = fl.strip()
        got[n] = tr.strip()
    return got, flags, [n for n in want if n not in got]


USAGE = {"in": 0, "out": 0}
LOCK = __import__("threading").Lock()


def bpath(model, start):
    tag = re.sub(r"[^A-Za-z0-9._-]", "_", model)
    d = os.path.join(RES, tag)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "%d.json" % start)


# Per-batch glossary injection: only terms actually present in the batch are
# appended to the system prompt (keeps the prompt lean and relevant).
GLOSSARY_TERMS = [
    (r"\bwanted\b", 'Wanted level = Level Buronan (BUKAN "Level Buruan" — buruan = '
                    'hasil buruan/cepetan; wanted = buronan yang dikejar polisi); '
                    '"Wanted" sendiri = Buronan (kapitalisasi mengikuti sumber).'),
    (r"\bmissions?\b", "Mission = Misi."),
    (r"\bheist\b", "Heist = Perampokan."),
    (r"\bcops?\b", "cops = polisi."),
    (r"\bvehicles?\b", 'vehicle = kendaraan (street: "wo"/"mob").'),
    (r"\bbackup\b", "backup = backup."),
    (r"\bcopy\b|\bradio\b|\bdispatch\b|10-\d",
     'radio police = formal; jargon radio "copy"/"copy that" = Diterima '
     '(BUKAN "salin").'),
    (r"\bsecurity\b", 'Security = Security (tetap apa adanya sesuai kapitalisasi '
                      'sumber; JANGAN "Satpam"/"Keamanan").'),
    (r"\bwaink\b",
     'WAiNK (dengan huruf i) = nama aplikasi in-game, dipertahankan apa adanya '
     'dalam semua bentuk ("WAiNK", "WAiNKed", prompt "WAiNK IT" => "WAiNK IT"); '
     'JANGAN diterjemahkan "sikat"/"mainkan". "wank"/"wanker" tanpa huruf i '
     '= umpatan biasa, terjemahkan normal.'),
    (r"\bniggas?\b", 'nigga/niggas = tetap "nigga"/"niggas" apa adanya sesuai '
                      'bentuk sumber (JANGAN "anjir"/"bangsat" — penanda slang '
                      'identitas/suara karakter).'),
    (r"\bno titties\b",
     '"no titties" = "tepos" (slang dada rata; pertahankan register slang '
     'sumber, jangan dinetralkan jadi "nggak punya dada").'),
    (r"ma'?am\b|\bmadam\b", 'Ma\'am/Madam = Bu (TIDAK PERNAH "Maaf").'),
    (r"\bmiss\b|\blady\b|\bgirls?\b|\bladies\b",
     'Miss/Lady TUNGGAL (solo) = Mbak; young lady (tunggal) = Neng/Mbak '
     '(Neng = remaja, Mbak = dewasa); ladies/girls JAMAK = cewek-cewek/'
     'para nona (JANGAN "Mbak-mbak" — Mbak hanya untuk satu orang). '
     'PENGECUALIAN: "Miss + nama keluarga" dalam rujukan orang ketiga '
     '(berita/narasi) => tetap "Miss Rodriguez" (gelar Inggris dipertahankan).'),
    (r"\bsir\b|\bmister\b|\bmr\.", "Sir = Pak/Tuan; Mister/Mr. = Pak."),
    (r"\bofficer\b", 'Officer (vokatif polisi) = Pak (mis. "Yes, officer" => '
                     '"Siap, Pak.").'),
    (r"\bboss\b", "boss (vokatif) = Bos."),
    (r"\bdude\b", "dude (vokatif) = bro."),
    (r"\bbabe\b", "babe (vokatif intim) = sayang."),
    # Crime & NPC interaction terms.
    (r"\bsnitch\b", "snitch = cepu (pengadu / pemberi info ke polisi)."),
    (r"de-?escalat",
     'de-escalate = redakan (BUKAN "De-eskalasi" yang kaku).'),
    (r"\bdefuse\b",
     'defuse (prompt interaksi NPC, menenangkan situasi) = tenangkan '
     '(BUKAN "jinakkan").'),
    (r"antagoniz|provok", "antagonize/provoke = provokasi."),
    (r"pull(?:ed)?\s+over\b", 'pull over = menepi (perintah kendaraan berhenti '
                              'ke sisi jalan).'),
    (r"\bfreeze\b",
     'freeze! (perintah polisi) = jangan bergerak! (imperatif pendek tanpa '
     'pronomina, konsisten dengan register polisi).'),
    (r"\bstd\b|sexually transmitted",
     'CATATAN KHUSUS: STD = penyakit kelamin / infeksi menular seksual '
     '(JANGAN disingkat "PMS" — PMS = sindrom pramenstruasi).'),
]

_TM_CACHE = None
_TM_LOCK = threading.Lock()
TM_MAX_LEN = 60     # only short strings go into translation memory
TM_MAX_ENTRIES = 20


def _tm_index():
    """Normalized EN source text -> (line_no, translation) for short strings,
    latest checkpoint wins. Known-bad legacy patterns are excluded."""
    global _TM_CACHE
    if _TM_CACHE is not None:
        return _TM_CACHE
    with _TM_LOCK:
        if _TM_CACHE is not None:
            return _TM_CACHE
        en = {n: t for n, t in load_trans()}
        latest = {}  # line_no -> (mtime, translation)
        if os.path.isdir(RES):
            for tag in os.listdir(RES):
                d = os.path.join(RES, tag)
                if not os.path.isdir(d):
                    continue
                for fn in os.listdir(d):
                    if not fn.endswith(".json"):
                        continue
                    fp = os.path.join(d, fn)
                    try:
                        j = json.load(open(fp, encoding="utf-8"))
                        mt = os.path.getmtime(fp)
                    except Exception:
                        continue
                    for k, tr in j.get("got", {}).items():
                        try:
                            n = int(k)
                        except (TypeError, ValueError):
                            continue
                        if n not in latest or mt > latest[n][0]:
                            latest[n] = (mt, tr)
        # Manual overrides (manual_overrides.tsv) win over checkpoints EVERYWHERE,
        # including translation memory: without this, a new batch whose short EN
        # source equals an overridden line (e.g. "Defuse" -> "Jinakkan") would be
        # suggested the OLD wrong checkpoint text again. Overlay them with mtime=inf.
        ob = os.path.join(BASE, "en_source", "manual_overrides.tsv")
        if os.path.exists(ob):
            for ln in open(ob, encoding="utf-8"):
                if not ln.strip() or ln.startswith("line_no\t"):
                    continue
                p = ln.rstrip("\n").split("\t")
                if len(p) >= 2 and p[0].isdigit() and p[1].strip():
                    latest[int(p[0])] = (float("inf"), p[1])
        idx = {}  # normalized source -> (mtime, line_no, translation)
        for n, (_mt, tr) in latest.items():
            src = en.get(n)
            if not src:
                continue
            key = " ".join(src.split())
            if len(key) > TM_MAX_LEN or not tr.strip() or tr.strip() == key:
                continue
            if re.search(r"\bburuan\b", tr, re.I) and re.search(r"\bwanted\b", key, re.I):
                continue  # legacy wrong term (Level Buruan) — do not propagate
            if re.search(r"\bsecurity\b", key, re.I) and re.search(r"\bsatpam\b", tr, re.I):
                continue  # legacy wrong term (Satpam) — do not propagate
            mt = latest[n][0]
            if key not in idx or mt > idx[key][0]:
                idx[key] = (mt, n, tr.strip())
        _TM_CACHE = {k: (n, tr) for k, (_mt, n, tr) in idx.items()}
        return _TM_CACHE


def _system_extra_for_batch(lines):
    """Glossary entries for terms present in this batch + TM matches for
    short repeated strings already translated on other lines."""
    joined = "\n".join(t for _n, t in lines)
    parts = []
    hits = [entry for pat, entry in GLOSSARY_TERMS if re.search(pat, joined, re.I)]
    if hits:
        parts.append("## GLOSARIUM BATCH\n" + "\n".join("- " + h for h in hits))
    tm = _tm_index()
    found = {}
    for n, t in lines:
        key = " ".join(t.replace("\n", " ").split())
        if len(key) > TM_MAX_LEN or key not in tm:
            continue
        src_line, tr = tm[key]
        if src_line != n:
            found[key] = tr
    if found:
        body = "\n".join('- "%s" => "%s"' % (k, found[k])
                         for k in sorted(found)[:TM_MAX_ENTRIES])
        parts.append("## TRANSLATION MEMORY\nString pendek berikut sudah punya "
                     "padanan baku; pakai yang sama persis demi konsistensi "
                     "(kecuali konteks baris ini jelas berbeda):\n" + body)
    return "\n\n".join(parts)


def _batch_once(key, model, lines, effort):
    want = [n for n, _ in lines]
    msg = "\n".join("%d\t%s" % (n, t.replace("\n", " ")) for n, t in lines)
    resp, usage = call_api(key, model, msg, effort=effort,
                           system_extra=_system_extra_for_batch(lines))
    got, flags, missing = parse_resp(resp, want)
    usage2 = {}
    if missing:  # one repair pass for dropped lines
        by_no = dict(lines)
        msg2 = "\n".join("%d\t%s" % (n, by_no[n].replace("\n", " "))
                         for n in missing)
        resp2, usage2 = call_api(
            key, model, msg2, effort=effort,
            system_extra=_system_extra_for_batch([(n, by_no[n]) for n in missing]))
        g2, f2, still = parse_resp(resp2, missing)
        got.update(g2)
        flags.update(f2)
        missing = still
    with LOCK:
        for u in (usage, usage2):
            USAGE["in"] += u.get("prompt_tokens", 0) + u.get("input_tokens", 0)
            USAGE["out"] += u.get("completion_tokens", 0) + u.get("output_tokens", 0)
    return got, flags, missing


def run_batch(key, model, lines, effort="low", fallback=""):
    try:
        got, flags, missing = _batch_once(key, model, lines, effort)
        return got, flags, missing, model
    except ContentFilterError:
        if not fallback:
            raise
        print("FILTERED start=%d -> retrying on %s" % (lines[0][0], fallback),
              flush=True)
        got, flags, missing = _batch_once(key, fallback, lines, effort)
        return got, flags, missing, fallback
    except (TimeoutError, socket.timeout, URLError, ConnectionError) as e:
        # Network/timeout death on the primary model: don't lose the batch,
        # hand it to the fallback model instead of failing outright.
        if not fallback:
            raise
        print("NET/TIMEOUT start=%d: %s -> retrying on %s" % (
            lines[0][0], e, fallback), flush=True)
        got, flags, missing = _batch_once(key, fallback, lines, effort)
        return got, flags, missing, fallback


def do_merge():
    # Dedupe by line number: if several checkpoints (different batch sizes,
    # models or prompt versions) cover the same line, keep the one from the
    # most recently written checkpoint file.
    rows = {}
    dups = 0
    for tag in sorted(os.listdir(RES)) if os.path.isdir(RES) else []:
        d = os.path.join(RES, tag)
        for fn in sorted(os.listdir(d)):
            fp = os.path.join(d, fn)
            try:
                j = json.load(open(fp, encoding="utf-8"))
            except Exception:
                continue
            mt = os.path.getmtime(fp)
            for n_s, tr in j["got"].items():
                n = int(n_s)
                prev = rows.get(n)
                if prev is not None:
                    dups += 1
                    if mt < prev[3]:
                        continue
                rows[n] = (j.get("model", tag), tr, j["flags"].get(n_s, ""), mt)
    with open(MERGED, "w", encoding="utf-8") as f:
        f.write("line_no\tmodel\ttranslation\tflag\n")
        for n in sorted(rows):
            m, t, fl, _ = rows[n]
            f.write("%d\t%s\t%s\t%s\n" % (n, m, t.replace("\n", " "), fl.replace("\n", " ")))
    print("merged %d rows (%d duplicate line entries dropped) -> %s"
          % (len(rows), dups, MERGED))


def pilot(models, lines, effort="low"):
    per = {}
    for m in models:
        key = load_key()
        got = {}
        for i in range(0, len(lines), 20):
            chunk = lines[i:i + 20]
            t0 = time.time()
            try:
                g, fl, miss, _fm = run_batch(key, m, chunk, effort=effort)
            except Exception as e:
                print("%s: batch %d..%d FAILED: %s" % (
                    m, chunk[0][0], chunk[-1][0], e), flush=True)
                continue
            got.update(g)
            print("%s: batch %d..%d missing=%d (%.0fs)" % (
                m, chunk[0][0], chunk[-1][0], len(miss), time.time() - t0),
                flush=True)
        per[m] = got
    with open(PILOT_OUT, "w", encoding="utf-8") as f:
        f.write("line_no\ten_source\t" + "\t".join(models) + "\n")
        for n, t in lines:
            f.write("%d\t%s\t%s\n" % (n, t.replace("\n", " "),
                                      "\t".join(per[m].get(n, "").replace("\n", " ")
                                                for m in models)))
    print("pilot compare -> %s" % PILOT_OUT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3.8-flash")
    ap.add_argument("--models", default="")
    ap.add_argument("--pilot", type=int, default=0)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=10 ** 12)
    ap.add_argument("--workers", type=int, default=20)
    ap.add_argument("--batch", type=int, default=100)
    ap.add_argument("--merge", action="store_true")
    ap.add_argument("--effort", default="low",
                    help="reasoning_effort: low|minimal|high or '' to omit")
    ap.add_argument("--fallback", default="",
                    help="model to retry content-filtered (400) batches on")
    ap.add_argument("--endpoint", default="",
                    help="override endpoint, e.g. local http://localhost:8080/v1/chat/completions")
    ap.add_argument("--max-tokens", type=int, default=0,
                    help="max_tokens per response (0 = server default)")
    ap.add_argument("--temperature", type=float, default=0.4,
                    help="sampling temperature (default 0.4; lower = less drift)")
    ap.add_argument("--timeout", type=int, default=180,
                    help="per-request HTTP timeout in seconds (default 180)")
    ap.add_argument("--no-stream", action="store_true",
                    help="disable SSE streaming (plain JSON responses)")
    a = ap.parse_args()
    global ENDPOINT, MAX_TOKENS, SKIP_AUTH, TEMPERATURE, HTTP_TIMEOUT, STREAM
    TEMPERATURE = a.temperature
    HTTP_TIMEOUT = a.timeout
    if a.no_stream:
        STREAM = False
    if a.endpoint:
        ENDPOINT = a.endpoint
        if "localhost" in a.endpoint or "127.0.0.1" in a.endpoint:
            SKIP_AUTH = True
    if a.max_tokens:
        MAX_TOKENS = a.max_tokens
    if a.merge:
        do_merge()
        return
    trans = load_trans()
    if a.pilot:
        models = [m for m in a.models.split(",") if m] or [a.model]
        pilot(models, trans[:a.pilot], a.effort)
        return
    todo = [(n, t) for n, t in trans if a.start <= n < a.end]
    batches = [todo[i:i + a.batch] for i in range(0, len(todo), a.batch)]
    # Coverage-based resume: a batch is pending only if at least one of its
    # lines is absent from EVERY checkpoint (any model folder). This keeps a
    # batch-size change (100 -> 50) from re-translating lines already done,
    # and keeps model switches from redoing paid batches.
    covered = set()
    if os.path.isdir(RES):
        for tag in os.listdir(RES):
            d = os.path.join(RES, tag)
            if not os.path.isdir(d):
                continue
            for fn in os.listdir(d):
                if not fn.endswith(".json"):
                    continue
                try:
                    j = json.load(open(os.path.join(d, fn), encoding="utf-8"))
                except Exception:
                    continue
                for k in j.get("got", {}):
                    try:
                        covered.add(int(k))
                    except (TypeError, ValueError):
                        pass
    pend = [b for b in batches if any(n not in covered for n, _ in b)]
    print("batches: %d total, %d pending (model=%s, workers=%d, batch=%d, stream=%s)"
          % (len(batches), len(pend), a.model, a.workers, a.batch, STREAM))
    key = load_key()
    t0 = time.time()
    done = 0
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(run_batch, key, a.model, b, a.effort,
                          a.fallback): b for b in pend}
        for fu in as_completed(futs):
            b = futs[fu]
            try:
                got, flags, missing, used = fu.result()
            except Exception as e:
                print("BATCH FAIL start=%d: %s" % (b[0][0], e))
                continue
            json.dump({"start": b[0][0], "model": used, "got": got,
                       "flags": flags, "missing": missing},
                      open(bpath(a.model, b[0][0]), "w", encoding="utf-8"),
                      ensure_ascii=False)
            done += 1
            el = time.time() - t0
            print("[%d/%d] start=%d lines=%d missing=%d  (%.0f s, in=%d out=%d)"
                  % (done, len(pend), b[0][0], len(b), len(missing), el,
                     USAGE["in"], USAGE["out"]), flush=True)
    do_merge()
    print("DONE %d strings in %.0f min; tokens in=%d out=%d"
          % (len(todo), (time.time() - t0) / 60, USAGE["in"], USAGE["out"]))


if __name__ == "__main__":
    main()
