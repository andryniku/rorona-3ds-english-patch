import sys,os,json,re
sys.path.insert(0,'/home/claude/tools'); sys.path.insert(0,'/home/claude/ev'); sys.argv=['x']
import typeset_ebm as T
src=open('/home/claude/tools/lytstatic.py').read(); ns={}
exec(src[:src.find('\ndef rebuild_flyt')],ns)   # ambil dict S
S=ns['S']
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
JP=re.compile('[぀-ヿ一-鿿]')
def clean(t): return re.sub('　+$','',t.replace('<CR>','\n')).rstrip()
F=Font(name='Arial',size=10); HB=Font(name='Arial',size=10,bold=True,color='FFFFFF'); HF=PatternFill('solid',fgColor='4F6D8F')
W=Alignment(wrap_text=True,vertical='top')
wb=Workbook(); g=wb.active; g.title='Panduan'
info=[('Isi file ini',''),('Dialog Event','Semua teks event/cerita (file event/*.ebm): Jepang asli 3DS berdampingan dengan Inggris yang ada di build event v16.'),
('Teks Game','Teks dari code.bin (menu, item, deskripsi, quest, help, dll) di build code_en_v31: Jepang asli -> Inggris. Teks yang sama hanya ditulis sekali; kolom "Muncul" = jumlah tempat teks itu dipakai.'),
('UI Layout','Teks statis di file layout (bflyt) dan label yang digambar di tekstur.'),
('',''),('Catatan','Baris baru di dalam sel = pindah baris di game. Tag seperti <CLGR>..<CLNR> = warna teks, %s/%d = diisi angka/nama oleh game.'),
('','Baris dialog berlabel "dummy" = teks tak terpakai di game, sengaja tidak diterjemahkan.'),
('Kalau ada yang mau dibetulin','Cukup ubah kolom English lalu kirim balik file ini.')]
for r in info: g.append(r)
for row in g.iter_rows():
    for c in row: c.font=F; c.alignment=W
g['A1'].font=Font(name='Arial',size=12,bold=True); g.column_dimensions['A'].width=26; g.column_dimensions['B'].width=110
for r in range(2,6): g.cell(r,1).font=Font(name='Arial',size=10,bold=True)
g.cell(7,1).font=Font(name='Arial',size=10,bold=True); g.cell(9,1).font=Font(name='Arial',size=10,bold=True)
def sheet(name,hdr,widths):
    ws=wb.create_sheet(name); ws.append(hdr)
    for i,c in enumerate(ws[1]): c.font=HB; c.fill=HF; c.alignment=Alignment(vertical='center')
    for i,w in enumerate(widths): ws.column_dimensions[chr(65+i)].width=w
    ws.freeze_panes='A2'; return ws
MODE={0:'balon',1:'dialog',2:'narasi',4:'teriak'}
SP={-1:'',0:'Rorona',1:'Sterk',10:'Astrid',12:'Hom'}
ws=sheet('Dialog Event',['File','Baris','Jenis','Pembicara (ID)','Japanese','English','Catatan'],[16,7,9,15,60,60,22])
srcd='/home/claude/evsrc/Event 3ds/event'; out='/home/claude/ev/out8/event'; n=0
for d in sorted(os.listdir(out)):
    for f in sorted(os.listdir(os.path.join(out,d))):
        a=T.read_ebm(os.path.join(srcd,d,f)); b=T.read_ebm(os.path.join(out,d,f))
        for i,((fa,ja),(fb,eb)) in enumerate(zip(a,b)):
            note='dummy / tak terpakai' if eb==ja else ''
            sp=SP.get(fb[1],'ID %d'%fb[1])
            ws.append([f.replace('EVENT_MESSAGE_','').replace('.ebm',''),i,MODE.get(fb[0],str(fb[0])),sp,clean(ja),clean(re.sub('<CLNR>$','',eb)),note]); n+=1
print('event',n)
ws2=sheet('Teks Game',['Offset','Japanese','English','Muncul'],[16,60,60,8])
rows=json.load(open('/tmp/claude-0/-home-claude/c12e5bc3-8a96-5170-9c38-928290209538/scratchpad/coderows.json'))
BAD=re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f\ufffd]')
rows=[r for r in rows if not BAD.search(r[1]+r[2])]
for r in rows: ws2.append([r[0],clean(r[1]),clean(r[2]),r[3]])
ws3=sheet('UI Layout',['Sumber','Japanese','English'],[22,40,40])
for k,v in S.items(): ws3.append(['layout (bflyt)',clean(k).replace('　',' ').strip(),clean(v).replace('　',' ').strip()])
TEX=[('カレンダー','進行中 / 完了','In Progress / Complete!'),('装備','装備中','Equipped'),('調合','基本コスト / 使用回数','Basic Cost / Uses'),
('調合結果','作成 / 経過 / 日 / 完成 / MP','Make / Pass / Day / Complete / MP'),('ショップ','限定 / レシピ / 通常 / 大量','Ltd. / Recipe / Reg. / Mass'),
('バトルコマンド','攻撃 / アイテム / スキル / 必殺技 / 防御 / 逃げる / 待機','Attack / Item / Skill / Special / Defend / Escape / Wait'),
('王国依頼','依頼進行状況','Assignment Progress')]
for a,b,c in TEX: ws3.append(['tekstur: '+a,b,c])
for w in (ws,ws2,ws3):
    for row in w.iter_rows(min_row=2):
        for c in row: c.font=F; c.alignment=W
    w.auto_filter.ref=w.dimensions
wb.save('/home/claude/xl/Rorona3DS_Terjemahan_Lengkap.xlsx'); print('ok',len(rows),len(S))
