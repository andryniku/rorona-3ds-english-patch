import struct,sys
O=open('/mnt/user-data/uploads/code.bin','rb').read(); B=open(sys.argv[1] if len(sys.argv)>1 else '/mnt/user-data/outputs/code_en_v32.bin','rb').read()
def isptr(X,a):
    v=struct.unpack_from('<I',X,a)[0]-0x100000
    return 0x100000<v<len(X) and X[v-1]==0 and X[v]!=0
out=[]
for a in range(0,min(len(O),len(B))-3,4):
    if O[a:a+4]!=B[a:a+4] and isptr(O,a) and isptr(B,a):
        nb=sum(isptr(O,a+d) for d in (-16,-12,-8,-4,4,8,12,16) if 0<=a+d<len(O)-4)
        out.append((a,nb))
print('changed ptr-like words',len(out))
sus=[(hex(a),nb) for a,nb in out if nb==0]
print('no-neighbor',len(sus)); print(sus[:80])
def table(a):
    for s in range(4,0x200,4):
        p=lambda k: 0<=a+k*s<len(O)-4 and isptr(O,a+k*s)
        if (p(1) and p(-1)) or (p(1) and p(2)) or (p(-1) and p(-2)): return True
    return False
rest=[a for a,nb in out if not table(a)]
print('not-in-table',len(rest))
def s(X,a): e=X.find(b'\0',a); return X[a:e].decode('utf8','replace')
for a in rest:
    wo=struct.unpack_from('<I',O,a)[0]; wb=struct.unpack_from('<I',B,a)[0]
    print(hex(a),hex(wo),'->',hex(wb),'|',s(O,wo-0x100000)[:18].replace('\n',' '),'->',s(B,wb-0x100000)[:24].replace('\n',' '))
