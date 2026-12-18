# Terapkan diff JSON (hasil di inputs/) ke code.bin asli:  python applydiff.py code.bin code_en_v7.diff.json out.bin
import json,sys,hashlib
O=bytearray(open(sys.argv[1],'rb').read()); d=json.load(open(sys.argv[2]))
h=hashlib.sha1(O).hexdigest()
if h!=d['base_sha1']: sys.exit('code.bin bukan versi dasar yang cocok (SHA-1 %s)'%h)
for off,hx in d['runs']:
    o=int(off,16); b=bytes.fromhex(hx); O[o:o+len(b)]=b
open(sys.argv[3],'wb').write(O); print('ok',len(d['runs']),'bagian')
