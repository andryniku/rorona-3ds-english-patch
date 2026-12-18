import sys,glob,os; sys.path.insert(0,'/home/claude/xl'); from tr1 import TR as A; from tr2 import TR as B2; from tr3 import TR as C; from tr4 import TR as D
TRA={**A,**B2,**C,**D}; sys.path.insert(0,'/home/claude/ev'); import typeset_ebm as T
from openpyxl import Workbook
from openpyxl.styles import Font,Alignment,PatternFill,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
J='/home/claude/evsrc/Event 3ds/event/'
SPK={0:'Rorona',1:'Sterk',10:'Astrid',12:'Hom',-1:'-'}
TYP={1:'Dialog',2:'Narasi / teks layar',4:'Teriakan / suara',0:'Balon'}
F=Font(name='Arial',size=10); FB=Font(name='Arial',size=10,bold=True,color='FFFFFF')
HF=PatternFill('solid',fgColor='5B3A29'); YF=PatternFill('solid',fgColor='FFF2CC'); GF=PatternFill('solid',fgColor='EEEEEE')
thin=Side(style='thin',color='BBBBBB'); BD=Border(left=thin,right=thin,top=thin,bottom=thin)
WR=Alignment(wrap_text=True,vertical='top')
wb=Workbook(); g=wb.active; g.title='Panduan'
rows=[('Script cerita tambahan Astrid (3DS) – Jepang + draf terjemahan Inggris (silakan dikoreksi)',),(),
('Cara isi',),
('• Kolom "English" (kuning) sudah berisi draf terjemahan. Koreksi langsung di kolom itu; kolom lain jangan diubah supaya bisa dimasukkan balik ke game.',),('• Pemisah baris di kolom English sudah diatur otomatis sesuai lebar kotak; boleh diubah (maks 3 baris).',),
('• Satu baris Excel = satu kotak dialog di game. Jangan tambah/hapus/geser baris.',),
('• Ganti baris di dalam kotak: tekan Alt+Enter di sel (atau tulis <CR>). Maksimal 3 baris per kotak, kira-kira ±36 huruf per baris.',),
('• Tag seperti <CLGR>…<CLNR> (teks warna hijau) biarkan tetap ada di sekitar kata yang sama.',),
('• Baris bertanda "dummy" tidak dipakai game – boleh dikosongkan.',),
('• Kolom "Pembicara": ID karakter dari file event (0 Rorona, 1 Sterk, 10 Astrid, 12 Hom). "-" = narasi/tanpa nama.',),
(),
('Contoh pengisian',),
('File','Idx','Japanese','English'),
('EVENT_MESSAGE_YZ01_020.ebm',2,'ほぅ…なかなか様になってきたじゃないか、\nロロナ',"Hmm... You're really getting the hang\nof this, Rorona."),
(),
('Isi file',),
('• Sheet "Astrid Story (YZ01)": cerita tambahan Astrid, 26 file event (YZ01_010–240), 472 baris.',),
('• File XS01_010 di game isinya persis sama dengan YZ01_020, jadi cukup terjemahkan YZ01_020.',),
('• Sheet "XS01_020 (obrolan)": 737 baris obrolan karakter khusus 3DS (bukan cerita Astrid). Opsional.',)]
for r in rows: g.append(list(r))
for c in g['A']: c.font=F
g['A1'].font=Font(name='Arial',size=13,bold=True); g['A3'].font=Font(name='Arial',size=11,bold=True); g['A11'].font=Font(name='Arial',size=11,bold=True); g['A15'].font=Font(name='Arial',size=11,bold=True)
for c in g[12]: c.font=FB; c.fill=HF
for c in g[13]: c.font=F; c.alignment=WR; c.border=BD
g['D13'].fill=YF
g.column_dimensions['A'].width=30; g.column_dimensions['B'].width=6; g.column_dimensions['C'].width=42; g.column_dimensions['D'].width=42
def sheet(title,files,TRX=None):
    SEEN={}
    ws=wb.create_sheet(title); H=['No','File','Idx','Jenis','Pembicara','Japanese','English','Jml baris JP','Catatan']
    ws.append(H)
    for c in ws[1]: c.font=FB; c.fill=HF; c.alignment=Alignment(vertical='center',wrap_text=True); c.border=BD
    n=0
    for f in files:
        for i,(fl,t) in enumerate(T.read_ebm(f)):
            n+=1; jp=t.replace('<CR>','\n'); note='dummy (tidak dipakai)' if t.strip()=='ダミー' else ''
            en=''
            if TRX is not None:
                src=TRX.get(n)
                if src is None and t in SEEN: src=SEEN[t]
                if src is not None:
                    SEEN.setdefault(t,src)
                    if src=='(dummy)': en=''
                    elif ' / ' in src: en=src.replace(' / ','\n')
                    else:
                        ls=T.wrap(src,T.budget(fl[0],fl[7],0.97)); en='\n'.join(ls)
                        if len(ls)>3: note=(note+'; ' if note else '')+'lebih dari 3 baris, perlu dipendekkan'
                else: note=(note+'; ' if note else '')+'BELUM diterjemahkan'
            ws.append([n,os.path.basename(f),i,TYP.get(fl[0],str(fl[0])),SPK.get(fl[1],f'ID {fl[1]}'),jp,en,jp.count('\n')+1,note])
            for c in ws[ws.max_row]: c.font=F; c.alignment=WR; c.border=BD
            ws.cell(ws.max_row,7).fill=YF
            if note: 
                for c in ws[ws.max_row]: c.fill=GF
    for col,w in zip('ABCDEFGHI',[6,30,5,16,11,48,48,8,20]): ws.column_dimensions[col].width=w
    ws.freeze_panes='F2'; ws.auto_filter.ref=f'A1:I{ws.max_row}'
    return n
a=sheet('Astrid Story (YZ01)',sorted(glob.glob(J+'YZ01/EVENT_MESSAGE_*.ebm')),TRA)
b=sheet('XS01_020 (obrolan)',[J+'XS01/EVENT_MESSAGE_XS01_020.ebm'])
wb.active=1
out='/mnt/user-data/outputs/Astrid_ExtraStory_JP-EN.xlsx'; wb.save(out); print(a,b,out)
