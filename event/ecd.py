import struct,json
def parse(d):
    n=struct.unpack_from('<I',d,0)[0]; p=4; R=[]
    for k in range(n):
        h=list(struct.unpack_from('<11i',d,p)); p+=44
        c=struct.unpack_from('<i',d,p)[0]; p+=4; conds=[]
        for j in range(c):
            l=struct.unpack_from('<i',d,p)[0]; p+=4
            conds.append(list(struct.unpack_from('<%dI'%l,d,p))); p+=4*l
        R.append((h,conds))
    return R,p
if __name__=='__main__':
    d=open('/home/claude/evsrc/Event 3ds/eventCheck/EventCheckDataAll.ecd','rb').read()
    R,p=parse(d); print(len(R),p,len(d))
    N=json.load(open('evnames.json'))
    for i in list(range(1040,1050))+list(range(788,794))+[0,1,2]:
        h,c=R[i]; print(i,N[i],h,[[hex(x) if x>0xffff else x for x in cc] for cc in c])
