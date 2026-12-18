import struct
def read(s):
    assert s[:4]==b'SARC'
    hdr,=struct.unpack_from('<H',s,4); fsz,doff=struct.unpack_from('<II',s,8)
    cnt,mult=struct.unpack_from('<HI',s,hdr+6)
    nodes=[];p=hdr+12; sfnt=p+16*cnt; names=sfnt+8
    for i in range(cnt):
        h,attr,st,en=struct.unpack_from('<IIII',s,p+16*i)
        no=(attr&0xffffff)*4; ne=s.find(b'\0',names+no); name=s[names+no:ne].decode()
        nodes.append([name,h,attr>>24,s[doff+st:doff+en],(doff+st)])
    return {'hdr':s[:hdr],'mult':mult,'nodes':nodes,'doff':doff}
def hname(name,mult):
    h=0
    for c in name.encode(): h=(h*mult+c)&0xffffffff
    return h
def write(arc):
    mult=arc['mult']; nodes=sorted(arc['nodes'],key=lambda n:hname(n[0],mult))
    cnt=len(nodes)
    names=b''; noff=[]
    for n in nodes:
        noff.append(len(names)//4); b=n[0].encode()+b'\0'; b+=b'\0'*((-len(b))%4); names+=b
    hdr=0x14; sfat=12+16*cnt; sfnt=8+len(names)
    doff=hdr+sfat+sfnt; doff=(doff+0x7f)&~0x7f
    data=b''; ent=[]
    for n in nodes:
        al=0x80
        pad=(-len(data))%al; data+=b'\0'*pad
        st=len(data); data+=n[3]; ent.append((st,len(data)))
    out=bytearray()
    out+=b'SARC'+struct.pack('<HHIIHH',0x14,0xfeff,0,doff,0x100,0)
    out+=b'SFAT'+struct.pack('<HHI',0xc,cnt,mult)
    for n,o,(st,en) in zip(nodes,noff,ent):
        out+=struct.pack('<IIII',hname(n[0],mult),(1<<24)|o,st,en)
    out+=b'SFNT'+struct.pack('<HH',8,0)+names
    out+=b'\0'*(doff-len(out)); out+=data
    struct.pack_into('<I',out,8,len(out))
    return bytes(out)
