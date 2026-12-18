import struct,sys
def blz_decompress(c):
    n=len(c); tb,add=struct.unpack_from('<II',c,n-8)
    dsize=n+add; d=bytearray(dsize); d[:n]=c
    idx=n-((tb>>24)&0xff); stop=n-(tb&0xffffff); out=dsize
    while idx>stop:
        idx-=1; ctl=c[idx]
        for _ in range(8):
            if idx<=stop or idx<=0 or out<=0: break
            if ctl&0x80:
                idx-=2; so=c[idx]|(c[idx+1]<<8); ss=((so>>12)&15)+3; so=(so&0xfff)+2
                for _ in range(ss):
                    v=d[out+so]; out-=1; d[out]=v
            else:
                idx-=1; out-=1; d[out]=c[idx]
            ctl=(ctl<<1)&0xff
    return bytes(d)
if __name__=='__main__':
    open(sys.argv[2],'wb').write(blz_decompress(open(sys.argv[1],'rb').read()))
