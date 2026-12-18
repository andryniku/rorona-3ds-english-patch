import struct,sys
O=open('/mnt/user-data/uploads/code.bin','rb').read(); B=open(sys.argv[1],'rb').read()
def isptr(X,a):
    if a<0 or a>len(X)-4: return False
    v=struct.unpack_from('<I',X,a)[0]-0x100000
    return 0x100000<v<len(X) and X[v-1]==0 and X[v]!=0
def run(a):
    best=(0,0)
    for s in range(4,0x204,4):
        n=1;k=1
        while isptr(O,a+k*s): n+=1;k+=1
        k=1
        while isptr(O,a-k*s): n+=1;k+=1
        if n>best[0]: best=(n,s)
    return best
res=[]
for a in range(0,min(len(O),len(B))-3,4):
    if O[a:a+4]!=B[a:a+4] and isptr(O,a) and isptr(B,a):
        n,s=run(a); res.append((a,n,s))
for a,n,s in res:
    if n<=4: print(hex(a),n,hex(s))
