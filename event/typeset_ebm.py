#!/usr/bin/env python3
"""
typeset_ebm.py  -  re-typeset file EVENT_MESSAGE_*.ebm (Atelier Rorona, Vita -> 3DS)

Masalah yang dibereskan / dilaporkan:
  * baris English kepanjangan -> keluar dari dialog box / ketabrak ikon sayap "next"
  * game memotong kata di tengah ("alw|ays") karena tidak ada <CR>
  * box dialog auto-size (mode 0, frame 0, mis. Astrid) lebarnya dihitung dari JUMLAH BYTE teks, bukan lebar render.
    Huruf English cuma 1 byte tapi lebar render ~7.5px, jadi box kekecilan dan teks keluar box (gelap di atas gelap).
    -> ditambah spasi full-width (U+3000, 3 byte, tidak kelihatan) di ujung baris terlebar supaya box melebar.
  * game MEMOTONG pesan di 70 karakter (CR dihitung 1). Teks Jepang asli maks 62, English Vita banyak yang lebih.
    Script ini tidak bisa menyingkat kalimat -> entri yang >70 ditandai OVER70 dan ditulis di over70.csv.

Cara kerja: tiap entri di-word-wrap pakai lebar huruf proporsional (tabel Arial-like, dikalibrasi dari screenshot
game), jumlah baris diminimalkan lalu dibagi rata, dan <CR> disisipkan. Entri yang sudah muat TIDAK disentuh.
Format .ebm tidak diubah sama sekali (header 8 int32 + panjang + teks UTF-8), jadi index ke file .ebd tetap aman.

Pakai:
  python typeset_ebm.py INPUT_EVENT_DIR OUTPUT_EVENT_DIR [--margin 0.97] [--overrides overrides.json] [--report report.csv]

  --margin  0.97 = pakai 97% dari lebar terkalibrasi. Kalau di game masih ada baris yang nabrak, turunkan (0.94, 0.92).
            Kalau barisnya terlalu pendek / terlalu sering jadi 3 baris, naikkan (0.99, 1.0).
"""
import argparse, csv, json, math, os, re, struct, sys, unicodedata

# ---------------------------------------------------------------- format .ebm
def read_ebm(path):
    b = open(path, "rb").read()
    n = struct.unpack_from("<I", b, 0)[0]
    off, out = 4, []
    for _ in range(n):
        f = struct.unpack_from("<8i", b, off); off += 32      # mode, chara, ?, name, buc, pos, index, frame
        ln = struct.unpack_from("<I", b, off)[0]; off += 4
        raw = b[off:off + ln]; off += ln
        out.append([f, raw.rstrip(b"\0").decode("utf-8")])
    if off != len(b): raise ValueError(f"{path}: ukuran tidak cocok")
    return out

def write_ebm(path, entries):
    parts = [struct.pack("<I", len(entries))]
    for f, text in entries:
        raw = text.encode("utf-8") + b"\0"
        parts += [struct.pack("<8i", *f), struct.pack("<I", len(raw)), raw]
    open(path, "wb").write(b"".join(parts))

# ---------------------------------------------------------------- metrik lebar huruf (em)
WIDTH = {
    ' ': 0.2778,
    '!': 0.2778,
    '"': 0.355,
    '#': 0.5562,
    '$': 0.5562,
    '%': 0.8892,
    '&': 0.667,
    "'": 0.1909,
    '(': 0.333,
    ')': 0.333,
    '*': 0.3892,
    '+': 0.584,
    ',': 0.2778,
    '-': 0.333,
    '.': 0.2778,
    '/': 0.2778,
    '0': 0.5562,
    '1': 0.5562,
    '2': 0.5562,
    '3': 0.5562,
    '4': 0.5562,
    '5': 0.5562,
    '6': 0.5562,
    '7': 0.5562,
    '8': 0.5562,
    '9': 0.5562,
    ':': 0.2778,
    ';': 0.2778,
    '<': 0.584,
    '=': 0.584,
    '>': 0.584,
    '?': 0.5562,
    '@': 1.0151,
    'A': 0.667,
    'B': 0.667,
    'C': 0.7222,
    'D': 0.7222,
    'E': 0.667,
    'F': 0.6108,
    'G': 0.7778,
    'H': 0.7222,
    'I': 0.2778,
    'J': 0.5,
    'K': 0.667,
    'L': 0.5562,
    'M': 0.833,
    'N': 0.7222,
    'O': 0.7778,
    'P': 0.667,
    'Q': 0.7778,
    'R': 0.7222,
    'S': 0.667,
    'T': 0.6108,
    'U': 0.7222,
    'V': 0.667,
    'W': 0.9439,
    'X': 0.667,
    'Y': 0.667,
    'Z': 0.6108,
    '[': 0.2778,
    '\\': 0.2778,
    ']': 0.2778,
    '^': 0.4692,
    '_': 0.5562,
    '`': 0.333,
    'a': 0.5562,
    'b': 0.5562,
    'c': 0.5,
    'd': 0.5562,
    'e': 0.5562,
    'f': 0.2778,
    'g': 0.5562,
    'h': 0.5562,
    'i': 0.2222,
    'j': 0.2222,
    'k': 0.5,
    'l': 0.2222,
    'm': 0.833,
    'n': 0.5562,
    'o': 0.5562,
    'p': 0.5562,
    'q': 0.5562,
    'r': 0.333,
    's': 0.5,
    't': 0.2778,
    'u': 0.5562,
    'v': 0.5,
    'w': 0.7222,
    'x': 0.5,
    'y': 0.5,
    'z': 0.5,
    '{': 0.334,
    '|': 0.2598,
    '}': 0.334,
    '~': 0.584,
    '’': 0.2222,
    '‘': 0.2222,
    '“': 0.333,
    '”': 0.333,
    '…': 1.0,
    '–': 0.5562,
    '—': 1.0,
    'é': 0.5562,
    '♪': 0.5,
}
TOKEN = re.compile(r"<(CR|CLNR|CLGR|CLBL)>|<IM\d+>")
def _cw(c):
    if c in WIDTH: return WIDTH[c]
    if unicodedata.east_asian_width(c) in "WF": return 1.0
    return 0.55
def width(s):
    w, i = 0.0, 0
    while i < len(s):
        m = TOKEN.match(s, i)
        if m:
            if m.group(0).startswith("<IM"): w += 1.0         # ikon inline ~1 em
            i = m.end(); continue                              # token warna: lebar 0
        w += _cw(s[i]); i += 1
    return w

# ---------------------------------------------------------------- kapasitas box
# Baris terpanjang yang TERBUKTI muat di game (screenshot Rorona): "Why do I have to do this? I mean, she alw" = 18.57 em.
BASE_FIT_EM = 18.57
# kapasitas dalam half-width unit, diukur dari teks Jepang asli 3DS (segmen <CR> terpanjang per tipe box); default 40
CAP_UNITS = {(0, 1): 40, (1, 5): 38, (3, 0): 35, (3, 1): 34, (2, 0): 39, (0, 0): 33}   # (2,0): terukur dari tutorial bingo; (0,0): box auto-size -> baris lebih pendek
DEFAULT_CAP = 40
MAX_LINES = 3
SKIP_FRAMES = {7}                       # frame 7 = banner SYSTEM / dummy
CR = "<CR>"
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")

EM_FIXED = {(2, 0): 18.0}               # tutorial box: terukur dari screenshot ("...receive a stam" 18.2 em muat)
def budget(mode, frame, margin):
    if (mode, frame) in EM_FIXED: return EM_FIXED[(mode, frame)]
    return BASE_FIT_EM * margin * CAP_UNITS.get((mode, frame), DEFAULT_CAP) / 40.0

def _words(text):
    flat = re.sub(r"\s*<CR>\s*", " ", text).strip()
    return re.sub(r"[ \t]+", " ", flat).split(" ")

def _break_long(word, bud):
    if width(word) <= bud or "-" not in word: return [word]
    out, cur = [], ""
    for p in re.findall(r"[^-]+-?|-", word):
        if cur and width(cur + p) > bud: out.append(cur); cur = p
        else: cur += p
    return out + [cur] if cur else out

def wrap(text, bud):
    ws = []
    for w in _words(text): ws.extend(_break_long(w, bud))
    n = len(ws)
    if n == 0: return [""]
    sp = width(" ")
    ww = [width(w) for w in ws]
    def lw(i, j): return sum(ww[i:j]) + sp * (j - i - 1)
    k, cur, cnt = 1, 0.0, 0                                   # jumlah baris minimum (greedy)
    for x in ww:
        if cnt == 0: cur, cnt = x, 1
        elif cur + sp + x <= bud: cur += sp + x; cnt += 1
        else: k += 1; cur, cnt = x, 1
    if k == 1: return [" ".join(ws)]
    INF = float("inf")                                        # bagi rata: min sum(slack^2), baris akhir bobot kecil
    best = [[INF] * (n + 1) for _ in range(k + 1)]; prev = [[-1] * (n + 1) for _ in range(k + 1)]
    best[0][0] = 0.0
    for r in range(1, k + 1):
        for j in range(1, n + 1):
            for i in range(r - 1, j):
                if best[r - 1][i] == INF: continue
                w = lw(i, j)
                if w > bud and j - i > 1: continue
                slack = max(bud - w, 0.0)
                c = best[r - 1][i] + slack * slack * (0.15 if (r == k and j == n) else 1.0)
                if c < best[r][j]: best[r][j], prev[r][j] = c, i
    if best[k][n] == INF:                                     # fallback greedy
        lines, line = [], ""
        for w in ws:
            t = (line + " " + w) if line else w
            if line and width(t) > bud: lines.append(line); line = w
            else: line = t
        return lines + [line]
    lines, j = [], n
    for r in range(k, 0, -1):
        i = prev[r][j]; lines.append(" ".join(ws[i:j])); j = i
    return lines[::-1]

def typeset(fields, text, margin, pad=True, balloon=False):
    mode, frame = fields[0], fields[7]
    if frame in SKIP_FRAMES or JP.search(text): return text, "skip"
    if pad and (mode, frame) in AUTOSIZE:              # balon auto-size: bungkus <=19.3 em + padding di baris terpendek
        import sys; sys.path.insert(0, '/home/claude/tools'); import fixpad
        new = fixpad.fix(text)
        return new, ("ok+boxpad" if new != text else "ok")
    bud = budget(mode, frame, margin)
    segs = text.split(CR)
    if len(segs) <= MAX_LINES and all(width(s) <= bud for s in segs): new, st = text, "ok"   # sudah muat
    else:
        lines = wrap(text, bud)
        new, st = CR.join(lines), ("rewrapped" if len(lines) <= MAX_LINES else "OVERFLOW")
    if pad and (mode, frame) in AUTOSIZE:
        padded = pad_autosize(new)
        if padded != new: new, st = padded, st + "+boxpad"
    elif pad and balloon:      # event balon: baris ini bisa tampil sebagai balon auto-size ATAU jendela biasa
        import sys; sys.path.insert(0, '/home/claude/tools'); import fixpad
        padded = fixpad.fix(text, lim=bud, cap=bud, minlim=12.0)
        if padded != new: new, st = padded, st + "+balloonpad"
    return new, st

# ---------------------------------------------------------------- box auto-size & batas 70 karakter
MAX_CHARS = 150                          # TextBox_Main/BMain: 302 byte UTF-16 = 150 karakter (setelah over.arc dipatch). Game asli: 70
AUTOSIZE = {(0, 0)}                      # (mode, frame) yang lebar box-nya mengikuti teks
PX_PER_EM = 16.0                         # terukur 15.4-15.6 px per em Liberation Sans di 2 screenshot; 16 = konservatif
BOX_A, BOX_C = 4.68, 44.4                # lebar box (px native) = BOX_A * byte_baris_terpanjang + BOX_C  (terukur)
BOX_MARGIN = 40                          # sisa kiri+kanan antara teks dan tepi box (diperlebar supaya box lebih lega)
BOX_MAX = 372                            # box tidak boleh melebihi ini (layar 400px)
FW_SPACE = "\u3000"
_TOK = re.compile(r"<(CLNR|CLGR|CLBL|IM\d+)>")

def chars_used(text):
    return len(_TOK.sub("\x02", text.replace(CR, "\x01")))

def pad_autosize(text):
    lines = text.split(CR)
    plain = [_TOK.sub("", l) for l in lines]
    rend = [PX_PER_EM * width(l) for l in lines]
    wi = max(range(len(lines)), key=lambda i: rend[i])        # baris terlebar (secara render)
    need_bytes = math.ceil((max(rend) + BOX_MARGIN - BOX_C) / BOX_A)
    max_bytes = math.floor((BOX_MAX - BOX_C) / BOX_A)
    need_bytes = min(need_bytes, max_bytes)
    cur = max(len(p.encode("utf-8")) for p in plain)
    if cur >= need_bytes: return text
    k = math.ceil((need_bytes - cur) / 3)
    k = min(k, MAX_CHARS - chars_used(text))        # padding tidak boleh bikin entri melewati batas 70 karakter
    if k <= 0: return text
    lines[wi] += FW_SPACE * k
    return CR.join(lines)

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--margin", type=float, default=0.97)
    ap.add_argument("--overrides", default=None, help="json: [{file, pos, orig, new}] teks pengganti (orig harus cocok)")
    ap.add_argument("--no-boxpad", action="store_true", help="matikan spasi full-width untuk box auto-size")
    ap.add_argument("--report", default="report.csv")
    ap.add_argument("--over70", default="over_limit.csv")
    ap.add_argument("--max-chars", type=int, default=150, help="batas karakter per pesan (CR=1). 150 = setelah patch over.arc, 70 = game asli")
    a = ap.parse_args()
    global MAX_CHARS; MAX_CHARS = a.max_chars
    ov = {}
    if a.overrides and os.path.exists(a.overrides):
        for o in json.load(open(a.overrides, encoding="utf-8")): ov[(o["file"], o["pos"])] = o
    rows, over, stat = [], [], {}
    for root, _, files in os.walk(a.src):
        for fn in sorted(files):
            if not fn.lower().endswith(".ebm"): continue
            sp = os.path.join(root, fn); rel = os.path.relpath(sp, a.src)
            ents = read_ebm(sp)
            balloon = any(e[0][0] == 0 and e[0][7] == 0 for e in ents)
            for pos, ent in enumerate(ents):
                f, t = ent
                o = ov.get((fn, pos))
                t_in, note = (o["new"], "override") if (o and o["orig"] == t) else (t, "")
                new, st = typeset(f, t_in, a.margin, pad=not a.no_boxpad, balloon=balloon)
                if st == "skip" and JP.search(t) and f[7] not in SKIP_FRAMES and t.strip() not in ("ダミー", "<CR>ダミー", "欠番"):
                    rows.append([rel, pos, f[6], f"{f[0]},{f[7]}", "UNTRANSLATED_JP", t, ""])
                n = chars_used(new)
                if st != "skip" and n > MAX_CHARS:
                    over.append([rel, pos, f"{f[0]},{f[7]}", n, n - MAX_CHARS, new.replace(FW_SPACE, "")])
                    st += f"|OVER{MAX_CHARS}"
                if note: st = "override+" + st
                stat[st] = stat.get(st, 0) + 1
                if new != t: rows.append([rel, pos, f[6], f"{f[0]},{f[7]}", st, t, new])
                ent[1] = new
            dp = os.path.join(a.dst, rel); os.makedirs(os.path.dirname(dp), exist_ok=True)
            write_ebm(dp, ents)
    with open(a.report, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh); w.writerow(["file", "pos", "ebd_index", "mode,frame", "status", "before", "after"]); w.writerows(rows)
    with open(a.over70, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh); w.writerow(["file", "pos", "mode,frame", "chars", "over_by", "text"])
        w.writerows(sorted(over, key=lambda r: (-r[4], r[0], r[1])))
    print("selesai:", stat)
    print(f"entri > {MAX_CHARS} karakter (akan terpotong di game): {len(over)}  -> {a.over70}")
    print("report:", a.report)

if __name__ == "__main__":
    main()
