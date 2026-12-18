# Sinkronkan ebm hasil (Vita EN) dengan struktur 3DS: field 3DS, jumlah entri 3DS, file khusus 3DS dikembalikan.
import sys,os,glob,shutil; sys.path.insert(0,'/home/claude/ev'); import typeset_ebm as T
J='/home/claude/evsrc/Event 3ds/event/'; SRC='/home/claude/ev/out7/event/'; DST='/home/claude/ev/out8/event/'
shutil.rmtree('/home/claude/ev/out8',ignore_errors=True); shutil.copytree(SRC,DST)
TUT=["Monsters roam the gathering points. A battle starts if you touch one.",
 "Press Y to swing your staff.",
 "If you hit a monster with your staff, you can start the battle with the advantage.",
 "The battle ends when either side is completely defeated.",
 "If the whole party's HP drops to 0, you'll be sent back to the workshop.",
 "Of course, the days for the trip back will pass too, so be careful.",
 "In battle, characters move and act in order from the top of the time card.",
 "When moving, you can go anywhere in the light blue grid, but the range differs for each character.",
 "While moving, press Up or Down on the +Control Pad to zoom in and out.",
 "After moving, choose a command like Attack or Skill. Your time card moves depending on the type of action.",
 "If no target is in range, you can choose Wait. Waiting gets your next turn sooner than Defend.",
 "Some characters have attacks or skills that work from a distance. Try different things to gain the upper hand.",
 "You can also use shortcuts: Y for Attack, L for Items, and R for Skills. Make good use of them.",
 "Alchemists can use the items in their basket to attack or heal.",
 "Your party's actions fill the Assist Gauge. When it's full, you can use an assist.",
 "Press the button shown on screen to follow up Rorona's attack or protect her.",
 "In Auto Battle, just choose a target and the character will move and attack automatically."]
log=[]
# --- cerita tambahan Astrid (YZ01, khusus 3DS): terjemahan dari spreadsheet (dikoreksi user)
from openpyxl import load_workbook
FIXE={359:"You're using harsh words again, Sir Knight."}
_ws=load_workbook('/home/claude/ev/astrid_en.xlsx')['Astrid Story (YZ01)']; _AST={}
for r in _ws.iter_rows(min_row=2,values_only=True):
    if r[0] is None: continue
    en=FIXE.get(r[0],r[6]); _AST.setdefault(r[1],{})[r[2]]=en
for fn,rows in _AST.items():
    a=T.read_ebm(J+'YZ01/'+fn); nb=[]
    for i,(fl,t) in enumerate(a):
        en=rows.get(i)
        if not en or t.strip()=='ダミー': nb.append([fl,t]); continue
        en=en.replace('\r','').strip(); bud=T.budget(fl[0],fl[7],0.97)
        ls=[l.strip() for l in en.replace('<CR>','\n').split('\n') if l.strip()]
        if any(T.width(l)>bud for l in ls) or len(ls)>3: ls=T.wrap(' '.join(ls),bud)
        nb.append([fl,'<CR>'.join(ls)])
    os.makedirs(DST+'YZ01',exist_ok=True); T.write_ebm(DST+'YZ01/'+fn,nb)
    if fn=='EVENT_MESSAGE_YZ01_020.ebm':
        os.makedirs(DST+'XS01',exist_ok=True); T.write_ebm(DST+'XS01/EVENT_MESSAGE_XS01_010.ebm',nb)   # XS01_010 = isi sama
print('Astrid YZ01 ditulis',len(_AST))
for f in sorted(glob.glob(J+'*/*.ebm')):
    r=os.path.relpath(f,J); o=DST+r; a=T.read_ebm(f)
    if r=='XS01/EVENT_MESSAGE_XS01_020.ebm':      # obrolan NPC era Astrid (khusus 3DS): terjemahan baru + teks EN yg sudah ada
        import json; sys.path.insert(0,'/home/claude/xl'); from xs_tr import TR; UX={int(k):v for k,v in json.load(open('/home/claude/xl/xs_user.json')).items()}   # koreksi user dari Excel
        K={int(k):v for k,v in json.load(open('/home/claude/xl/xs_known.json'))['known'].items()}; nb=[]
        for i,(fl,t) in enumerate(a):
            en=UX.get(i) or K.get(i) or TR[t]; bud=T.budget(fl[0],fl[7],0.97)
            ls=[l.strip() for l in en.replace('<CR>','\n').split('\n') if l.strip()]
            if any(T.width(l)>bud for l in ls) or len(ls)>3: ls=T.wrap(' '.join(ls),bud)
            assert len(ls)<=3,(i,ls); nb.append([fl,'<CR>'.join(ls)])
        os.makedirs(os.path.dirname(o),exist_ok=True); T.write_ebm(o,nb); log.append((r,'terjemahan %d'%len(nb))); continue
    if r=='AA01/EVENT_MESSAGE_AA01_010.ebm':      # khusus 3DS / dummy: pakai file asli 3DS
        os.makedirs(os.path.dirname(o),exist_ok=True); shutil.copy(f,o); log.append((r,'asli 3DS')); continue
    if not os.path.exists(o): continue
    b=T.read_ebm(o)
    if r=='MA01/EVENT_MESSAGE_MA01_130.ebm':
        assert len(a)==32 and len(TUT)==17
        nb=[[a[i][0],b[i][1]] for i in range(15)]
        for i,t in enumerate(TUT):
            fl=a[15+i][0]; ln=T.wrap(t,T.budget(fl[0],fl[7],0.97)); assert len(ln)<=3,(t,ln); nb.append([fl,'<CR>'.join(ln)])
        T.write_ebm(o,nb); log.append((r,'tutorial 3DS 17 baris')); continue
    assert len(a)==len(b),r
    ch=sum(x[0]!=y[0] for x,y in zip(a,b))
    if ch: T.write_ebm(o,[[x[0],y[1]] for x,y in zip(a,b)]); log.append((r,f'field 3DS {ch}'))
for x in log: print(*x)
# tag ikon tombol Vita (<IMxx>) tidak dipakai di 3DS -> tulis nama tombol 3DS
FIX={('YM08/EVENT_MESSAGE_YM08_070.ebm',0):"You can visit gathering areas from the world map. Select the one you want and press A.",
 ('YM08/EVENT_MESSAGE_YM08_100.ebm',0):"Some obstacles like rocks can be destroyed with bombs. Approach them and press A when a ! appears.",
 ('YM08/EVENT_MESSAGE_YM08_110.ebm',1):"Approach and press A when a ! appears. The usable items in your basket will be shown.",
 ('YM08/EVENT_MESSAGE_YM08_060.ebm',1):"Press R to show the destinations, and you can move to any of them instantly.",
 ('MA02/EVENT_MESSAGE_MA02_020.ebm',2):"If your party falls in battle, Rorona and the others will be sent back to Arland with their HP still low.",
 ('MA02/EVENT_MESSAGE_MA02_020.ebm',3):"Of course, the travel days will pass too, so try your best not to let your party fall in battle.",
 ('MA01/EVENT_MESSAGE_MA01_020.ebm',46):"Remember to save often.",
 ('MA02/EVENT_MESSAGE_MA02_110.ebm',1):"While walking around town, press L to open the shortcut menu."}
for (r,i),t in FIX.items():
    e=T.read_ebm(DST+r); fl=e[i][0]; ln=T.wrap(t,T.budget(fl[0],fl[7],0.97)); assert len(ln)<=3,(t,ln)
    e[i][1]='<CR>'.join(ln); T.write_ebm(DST+r,e); print(r,i,e[i][1])
# semua baris dialog (frame 3) bisa tampil sebagai balon auto-size -> beri padding seperti file balon
sys.path.insert(0,'/home/claude/tools'); import fixpad
import numpy as np
def evfix(t,bud,lo=10.9):
    flat=' '.join(l.rstrip('\u3000').strip() for l in t.split('<CR>'))
    if lo<10.9:   # mode 3: coba semua titik potong 2 baris, pilih yang paling seimbang
        w=flat.split(' '); best=None
        for k in [0]+list(range(1,len(w))):
            lines=[flat] if k==0 else [' '.join(w[:k]),' '.join(w[k:])]
            if max(T.width(l) for l in lines)>bud: continue
            r=fixpad._place(lines,fixpad.need_bytes(lines),bud)
            if r:
                sc=(len(r),max(T.width(l) for l in r))
                if best is None or sc<best[0]: best=(sc,r)
        if best: return '<CR>'.join(best[1])
    for L in np.arange(bud,lo,-0.25):
        lines=T.wrap(flat,L)
        if len(lines)>3: continue
        r=fixpad._place(lines,fixpad.need_bytes(lines),bud)
        if r: return '<CR>'.join(r)
npad=0
for f in sorted(glob.glob(DST+'*/*.ebm')):
    e=T.read_ebm(f); ch=False
    for x in e:
        fl,t=x
        if not ((fl[7]==3 and fl[0] in (1,4)) or fl[0]==3) or T.JP.search(t) or '<CR><CR>' in t: continue
        bud=T.budget(fl[0],fl[7],0.97); nt=evfix(t,bud,5.0 if fl[0]==3 else 10.9) or t
        if nt!=t and T.chars_used(nt)<=150 and nt.count('<CR>')<=2: x[1]=nt; ch=True; npad+=1
    if ch: T.write_ebm(f,e)
print('padding balon',npad)
# box masih lebih sempit dari teks -> bungkus ulang seimbang (maks 3 baris) supaya ada baris pendek untuk padding
import numpy as np
nre=0
for f in sorted(glob.glob(DST+'*/*.ebm')):
    e=T.read_ebm(f); ch=False
    for x in e:
        fl,t=x
        if not ((fl[7]==3 and fl[0] in (1,4)) or fl[0]==3) or T.JP.search(t) or '<CR><CR>' in t: continue
        core=[l.rstrip('\u3000') for l in t.split('<CR>')]
        if max(len(fixpad.plain(l).encode()) for l in t.split('<CR>'))>=fixpad.need_bytes(core): continue
        nt=evfix(t,T.budget(fl[0],fl[7],0.97))
        if nt and T.chars_used(nt)<=150: x[1]=nt; ch=True; nre+=1
    if ch: T.write_ebm(f,e)
print('bungkus ulang balon',nre)
import subprocess
assert not subprocess.run(['grep','-rla','<IM',DST],capture_output=True).stdout
# sisa balon yang masih lebih sempit dari teksnya: tambahkan tag <CLNR> (tak terlihat) di ujung baris terpanjang
# -> jumlah byte baris bertambah sehingga kotak auto-size ikut melebar (percobaan; tanpa efek bila game tidak menghitung tag)
import math
ntag=0
for f in sorted(glob.glob(DST+'*/*.ebm')):
    e=T.read_ebm(f); ch=False
    for x in e:
        fl,t=x
        if not ((fl[7]==3 and fl[0] in (1,4)) or fl[0]==3) or T.JP.search(t) or '<CR><CR>' in t: continue
        ls=t.split('<CR>'); pb=[len(fixpad.plain(l).encode()) for l in ls]
        nb=fixpad.need_bytes([l.rstrip('　') for l in ls]); d=nb-max(pb)
        if d<=0: continue
        k=min(6,math.ceil(d/6)); i=pb.index(max(pb))
        if T.chars_used(t)+k>150: continue
        ls[i]=ls[i]+'<CLNR>'*k; x[1]='<CR>'.join(ls); ch=True; ntag+=1
    if ch: T.write_ebm(f,e)
print('balon + tag',ntag)
