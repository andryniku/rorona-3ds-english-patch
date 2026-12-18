#!/usr/bin/env python3
"""
arc_tool.py - alat untuk file layout UI Atelier Rorona 3DS (*.arc.cx = BLZ + 0x90 + SARC berisi .bflyt)

  python arc_tool.py unpack  IN.arc.cx  OUT.arc          dekompres BLZ, buang byte 0x90 di depan -> SARC biasa
  python arc_tool.py pack    IN.arc     OUT.arc.cx       tambahkan 0x90 lalu kompres BLZ (aman utk dekompres in-place)
  python arc_tool.py list    IN.arc [--pane TextBox_Main]  daftar TextBox (txt1) + ukuran buffer teks (byte UTF-16) di semua .bflyt
  python arc_tool.py set     IN.arc OUT.arc --member NAMA.bflyt --pane NAMA_PANE --chars N
                                                           ubah batas karakter satu TextBox (buffer = N*2+2 byte). Ukuran file tidak berubah.
  python arc_tool.py dialog  IN.arc.cx OUT.arc.cx [--chars 150]
                                                           patch siap pakai untuk scene/MsWindow/over.arc.cx:
                                                           TextBox_Main (MswO_Main) 70 -> N karakter, TextBox_BName (MswO_Balloon) 10 -> 24 karakter

Field yang diubah: section txt1, u16 di offset +0x54 = ukuran buffer teks dalam BYTE (UTF-16 + NUL). 142 byte = 70 karakter.
"""
import struct, sys

import struct

def decode(pak):
    pak=bytes(pak); n=len(pak)
    inc_len=struct.unpack_from('<I',pak,n-4)[0]
    if inc_len==0: return pak[:n-4]
    hdr_len=pak[n-5]; enc_len=struct.unpack_from('<I',pak,n-8)[0]&0xFFFFFF
    dec_len=n-enc_len; raw_len=n+inc_len
    raw=bytearray(raw_len); raw[:dec_len]=pak[:dec_len]
    pi=n-hdr_len; ri=raw_len; mask=0; flags=0
    while ri>dec_len:
        mask>>=1
        if mask==0:
            pi-=1; flags=pak[pi]; mask=0x80
        if not flags&mask:
            pi-=1; ri-=1; raw[ri]=pak[pi]
        else:
            pi-=1; pos=pak[pi]<<8; pi-=1; pos|=pak[pi]
            ln=(pos>>12)+3; pos=(pos&0xFFF)+3
            if ri-ln<dec_len: ln=ri-dec_len
            for _ in range(ln):
                raw[ri-1]=raw[ri-1+pos]; ri-=1
    return bytes(raw)

def decode_inplace(pak):
    """Simulasi dekompres in-place: pak diletakkan di awal satu buffer sepanjang raw_len. Raise kalau penulis menimpa data yang belum dibaca."""
    pak=bytes(pak); n=len(pak)
    inc_len=struct.unpack_from('<I',pak,n-4)[0]
    if inc_len==0: return pak[:n-4]
    hdr_len=pak[n-5]; enc_len=struct.unpack_from('<I',pak,n-8)[0]&0xFFFFFF
    dec_len=n-enc_len; raw_len=n+inc_len
    buf=bytearray(raw_len); buf[:n]=pak
    pi=n-hdr_len; ri=raw_len; mask=0; flags=0
    while ri>dec_len:
        mask>>=1
        if mask==0:
            pi-=1; flags=buf[pi]; mask=0x80
        if not flags&mask:
            pi-=1; v=buf[pi]; ri-=1
            if ri<pi: raise ValueError("in-place: penulis menimpa data belum terbaca")
            buf[ri]=v
        else:
            pi-=1; pos=buf[pi]<<8; pi-=1; pos|=buf[pi]
            ln=(pos>>12)+3; pos=(pos&0xFFF)+3
            if ri-ln<dec_len: ln=ri-dec_len
            if ri-ln<pi: raise ValueError("in-place: penulis menimpa data belum terbaca")
            for _ in range(ln):
                buf[ri-1]=buf[ri-1+pos]; ri-=1
    return bytes(buf)

def encode(raw, max_cand=48):
    """Kompres dari belakang. Titik berhenti dipilih di tempat (produced-consumed) maksimum -> hasil aman untuk dekompres in-place.
    Bagian depan yang tidak dikompres menjadi raw prefix (dec_len)."""
    raw=bytes(raw); L=len(raw)
    if L<32: return raw+struct.pack('<I',0)
    table={}; inserted=L+1
    ri=L; produced=0; consumed=0
    tokens=[]        # (bytes_token, is_match, produced_after, consumed_after, starts_group)
    ntok=0; best_net=0; best_idx=-1
    while ri>0:
        while inserted-1>=ri+3:
            inserted-=1; e=inserted
            if e>=3: table.setdefault(raw[e-3:e],[]).append(e)
        bl=0; bp=0
        if ri>=3:
            cands=table.get(raw[ri-3:ri])
            if cands:
                cnt=0
                for e in reversed(cands):
                    pos=e-ri
                    if pos>4098: break
                    k=0; maxk=min(18,ri)
                    while k<maxk and raw[ri-1-k]==raw[e-1-k]: k+=1
                    if k>bl: bl=k; bp=pos
                    cnt+=1
                    if bl==18 or cnt>=max_cand: break
        starts = (ntok%8==0)
        if bl>=3:
            w=((bl-3)<<12)|(bp-3); tok=bytes([w>>8,w&0xFF]); ri-=bl; produced+=bl; match=True
        else:
            tok=bytes([raw[ri-1]]); ri-=1; produced+=1; match=False
        consumed+=len(tok)+(1 if starts else 0)
        tokens.append((tok,match,produced,consumed)); ntok+=1
        net=produced-consumed
        if net>best_net: best_net=net; best_idx=len(tokens)-1
    if best_idx<0: return raw+struct.pack('<I',0)
    use=tokens[:best_idx+1]
    produced=use[-1][2]; dec_len=L-produced
    stream=bytearray(); i=0
    while i<len(use):
        grp=use[i:i+8]; fb=0
        for j,(tok,match,_,_) in enumerate(grp):
            if match: fb|=(0x80>>j)
        stream.append(fb)
        for tok,_,_,_ in grp: stream.extend(tok)
        i+=8
    comp=bytes(reversed(stream))
    n=dec_len+len(comp)+8; inc_len=L-n
    if inc_len<=0: return raw+struct.pack('<I',0)
    return raw[:dec_len]+comp+struct.pack('<I',(n-dec_len)|(8<<24))+struct.pack('<I',inc_len)

def parse(s):
    """s = SARC tanpa byte 0x90 depan. return (nodes:list[(name,start,end)], data_off, bom_le)"""
    assert s[:4]==b'SARC'
    le = s[6:8]==b'\xff\xfe'
    e = '<' if le else '>'
    hdr,=struct.unpack_from(e+'H',s,4); fsz,doff=struct.unpack_from(e+'II',s,8)
    assert s[hdr:hdr+4]==b'SFAT'
    cnt,=struct.unpack_from(e+'H',s,hdr+6)
    nodes=[]; p=hdr+12
    sfnt=hdr+12+16*cnt; names_at=sfnt+8
    for i in range(cnt):
        h,attr,st,en=struct.unpack_from(e+'IIII',s,p+16*i)
        name=None
        if attr>>24:
            no=(attr&0xFFFFFF)*4; ne=s.find(b'\0',names_at+no); name=s[names_at+no:ne].decode('utf-8','replace')
        nodes.append((name,doff+st,doff+en))
    return nodes,doff,le

def to_sarc(cx):
    raw = decode(cx)
    if raw[0] != 0x90: sys.exit("bukan format .cx yang dikenal (byte pertama bukan 0x90)")
    return raw[1:]
def from_sarc(s): return encode(b"\x90" + s)

def txts(d):
    """semua txt1 di satu .bflyt: [(nama_pane, offset_buf_u16, buf_bytes, default_bytes)]"""
    assert d[:4] == b"FLYT", "bukan FLYT"
    hdr, = struct.unpack_from("<H", d, 6); cnt, = struct.unpack_from("<H", d, 0x10); p = hdr; out = []
    for _ in range(cnt):
        sz, = struct.unpack_from("<I", d, p + 4)
        if d[p:p+4] == b"txt1":
            name = d[p+0x0C:p+0x24].split(b"\0")[0].decode("utf-8", "replace")
            buf, ln = struct.unpack_from("<HH", d, p + 0x54); out.append((name, p + 0x54, buf, ln))
        p += sz
    return out

def members(s):
    nodes, _, le = parse(s)
    if not le: sys.exit("SARC big-endian tidak didukung")
    return nodes

def set_buf(s, member, pane, chars):
    s = bytearray(s); done = []
    for n, a, b in members(bytes(s)):
        if n and n.endswith(member):
            for name, off, buf, ln in txts(bytes(s[a:b])):
                if name == pane:
                    new = chars * 2 + 2
                    if new < ln: sys.exit("buffer baru lebih kecil dari teks default")
                    struct.pack_into("<H", s, a + off, new); done.append((n, pane, buf, new))
    if not done: sys.exit(f"pane {pane} tidak ditemukan di {member}")
    return bytes(s), done

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    cmd = a[0]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if cmd == "unpack": open(a[2], "wb").write(to_sarc(open(a[1], "rb").read())); print("ok ->", a[2])
    elif cmd == "pack": open(a[2], "wb").write(from_sarc(open(a[1], "rb").read())); print("ok ->", a[2])
    elif cmd == "list":
        s = open(a[1], "rb").read(); flt = opt("--pane")
        for n, x, y in members(s):
            if n and n.endswith(".bflyt"):
                for name, off, buf, ln in txts(s[x:y]):
                    if not flt or name == flt: print(f"{n}  {name:28} buf={buf:5}B  = {buf//2-1:4} karakter   (default {ln}B)")
    elif cmd == "set":
        s, done = set_buf(open(a[1], "rb").read(), opt("--member"), opt("--pane"), int(opt("--chars")))
        open(a[2], "wb").write(s); print(done)
    elif cmd == "dialog":
        n = int(opt("--chars", "150")); s = to_sarc(open(a[1], "rb").read())
        s, d1 = set_buf(s, "MswO_Main.bflyt", "TextBox_Main", n)
        s, d2 = set_buf(s, "MswO_Balloon.bflyt", "TextBox_BName", 24)
        out = from_sarc(s)
        assert decode(out) == b"\x90" + s and decode_inplace(out) == b"\x90" + s      # verifikasi sebelum menulis
        open(a[2], "wb").write(out); print(d1 + d2, "->", a[2], f"({len(out)} byte)")
    else: sys.exit(__doc__)

if __name__ == "__main__":
    main()
