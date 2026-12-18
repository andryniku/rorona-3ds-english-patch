import struct,sys,os
def level3(r):
    assert r[:4]==b'IVFC'
    # IVFC: master hash size at 0x8, level3 logical offset at 0x4C? use standard: level3 starts at align(0x60+masterhashsize, blocksize3)
    mhs=struct.unpack_from('<I',r,0x8)[0]; l3bs=1<<struct.unpack_from('<I',r,0x4C)[0]
    off=(0x60+mhs+l3bs-1)//l3bs*l3bs
    return off
def walk(r,base,cb):
    h=struct.unpack_from('<10I',r,base)
    dho,dhs,dmo,dms,fho,fhs,fmo,fms,fdo=h[1:10]
    def dirs(off,path):
        p,sib,child,file,nxt,nl=struct.unpack_from('<6I',r,base+dmo+off)
        name=r[base+dmo+off+24:base+dmo+off+24+nl].decode('utf-16le')
        here=path+'/'+name if off else ''
        f=file
        while f!=0xffffffff:
            fp,fsib,do,ds,fnx,fnl=struct.unpack_from('<IIQQII',r,base+fmo+f)
            fn=r[base+fmo+f+32:base+fmo+f+32+fnl].decode('utf-16le')
            cb(here+'/'+fn,base+fdo+do,ds); f=fsib
        c=child
        while c!=0xffffffff:
            dirs(c,here); c=struct.unpack_from('<I',r,base+dmo+c+4)[0]
    dirs(0,'')
if __name__=='__main__':
    r=open(sys.argv[1],'rb').read(); b=level3(r); out=sys.argv[2] if len(sys.argv)>2 else None
    def cb(p,o,s):
        print(s,p)
        if out:
            q=out+p; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(r[o:o+s])
    walk(r,b,cb)
