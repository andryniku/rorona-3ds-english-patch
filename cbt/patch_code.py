#!/usr/bin/env python3
"""
patch_code.py - terjemah in-place string di code.bin (Atelier Rorona 3DS) ke English.
Membaca translation_data.json (satu folder). Sebelum menulis, tiap lokasi DICEK: byte aslinya harus sama dengan teks Jepang di data
(kalau tidak -> abort). Ukuran file & semua pointer tidak berubah.

  python patch_code.py code.bin code_en.bin [opsi]

  --no-names         jangan terjemahkan nama karakter (tabel speaker 0x47d29c)
  --no-name-counts   jangan ubah field "jumlah karakter nama" di tabel itu
  --skip balloon,plain,raw,official   lewati kategori:
        balloon = dialog NPC/gumaman (baris pendek + padding box U+3000)
        plain   = dialog kalimat lain (toko, request, nama lokasi, label menu)
        raw     = string UI pendek (petunjuk tombol, istilah menu, daftar bahan/musuh)
        official = nama item, material, perlengkapan, varian sifat, monster dari English Vita (eboot)
Gunakan --skip untuk mencari kategori mana yang bikin masalah (bisect).
"""
import json, os, sys
args=[x for x in sys.argv[1:] if not x.startswith('--')]; flags=[x for x in sys.argv[1:] if x.startswith('--')]
skip=set()
if '--skip' in sys.argv: skip=set(sys.argv[sys.argv.index('--skip')+1].split(',')); args=[x for x in args if x not in (sys.argv[sys.argv.index('--skip')+1],)]
src,dst=args[0],args[1]
data=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'translation_data.json'),encoding='utf-8'))
b=bytearray(open(src,'rb').read()); orig=bytes(b)
def put(o,jp,en):
    jb=jp.encode('utf-8'); eb=en.encode('utf-8')
    if orig[o:o+len(jb)+1]!=jb+b'\0': sys.exit(f"abort: byte asli di 0x{o:x} tidak cocok ({jp[:12]!r}) - code.bin berbeda?")
    e=o+len(jb)
    while e<len(orig) and orig[e]==0: e+=1
    if len(eb)>e-o-1: sys.exit(f"abort: teks terlalu panjang di 0x{o:x}")
    b[o:o+len(jb)+1]=b'\0'*(len(jb)+1); b[o:o+len(eb)]=eb
n=0
if '--no-names' not in flags:
    for x in data['names']: put(x['offset'],x['jp'],x['en']); n+=1
    if '--no-name-counts' not in flags:
        for c in data['name_counts']:
            o=c['offset']
            if int.from_bytes(orig[o:o+4],'little')!=c['old']: sys.exit(f"abort: field count di 0x{o:x} tidak cocok")
            b[o:o+4]=c['new'].to_bytes(4,'little')
for x in data['dialog']:
    if x['kind'] in skip: continue
    put(x['offset'],x['jp'],x['en']); n+=1
open(dst,'wb').write(b); print(f"selesai: {n} string ditulis -> {dst}")
