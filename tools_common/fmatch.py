import struct,sys
O=open('/mnt/user-data/uploads/code.bin','rb').read(); N=open('/home/claude/upd2/code13.bin','rb').read()
def norm(b):
    w=list(struct.unpack('<%dI'%(len(b)//4),b)); r=[]
    for x in w:
        if (x>>24)&0xf in (0xa,0xb): x&=0xff000000   # b/bl
        elif (x&0x0f7f0000)==0x051f0000: x&=0xfffff000  # ldr pc-rel
        r.append(x)
    return r
def find(vaddr,n=12):
    f=vaddr-0x100000; pat=norm(O[f:f+4*n]); hits=[]
    NW=norm(N[:len(N)//4*4])
    for i in range(len(NW)-n):
        if NW[i]==pat[0] and NW[i:i+n]==pat: hits.append(0x100000+4*i)
    return hits
if __name__=='__main__':
    for a in sys.argv[1:]: print(a,[hex(h) for h in find(int(a,16))])
