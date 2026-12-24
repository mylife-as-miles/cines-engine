import struct,sys
d=open(sys.argv[1],'rb').read()
p=d.rfind(b'pdta'); C={}; i=p+4
while i < len(d)-8:
    tag=d[i:i+4]; n=struct.unpack('<I',d[i+4:i+8])[0]; C[tag]=d[i+8:i+8+n]; i+=8+n+(n&1)
def chunk(tag): return C[tag]
phdr=chunk(b'phdr'); pbag=chunk(b'pbag'); pgen=chunk(b'pgen'); inst=chunk(b'inst')
P=[(phdr[k*38:k*38+20].split(b'\0')[0].decode('latin1'),)+struct.unpack('<HHH',phdr[k*38+20:k*38+26]) for k in range(len(phdr)//38)]
I=[inst[k*22:k*22+20].split(b'\0')[0].decode('latin1') for k in range(len(inst)//22)]
want=[(int(a),int(b)) for a,b in (x.split(':') for x in sys.argv[2:])]
for pi,(name,prog,bank,bag) in enumerate(P[:-1]):
    if (bank,prog) not in want: continue
    print('==',bank,prog,name)
    for b in range(bag,P[pi+1][3]):
        g0=struct.unpack('<H',pbag[b*4:b*4+2])[0]; g1=struct.unpack('<H',pbag[(b+1)*4:(b+1)*4+2])[0]
        kr=None; ins=None
        for g in range(g0,g1):
            op,amt=struct.unpack('<HH',pgen[g*4:g*4+4])
            if op==43: kr=(amt&255,amt>>8)
            if op==41: ins=I[amt]
        if ins: print('  ',kr,ins)

ibag=chunk(b'ibag'); igen=chunk(b'igen'); shdr=chunk(b'shdr')
IB=[struct.unpack('<H',inst[k*22+20:k*22+22])[0] for k in range(len(inst)//22)]
SN=[shdr[k*46:k*46+20].split(b'\0')[0].decode('latin1') for k in range(len(shdr)//46)]
import os
for name in os.environ.get('INST','').split(','):
    if not name: continue
    k=I.index(name); print('##',name)
    for b in range(IB[k],IB[k+1]):
        g0=struct.unpack('<H',ibag[b*4:b*4+2])[0]; g1=struct.unpack('<H',ibag[(b+1)*4:(b+1)*4+2])[0]
        kr=None; s=None
        for g in range(g0,g1):
            op,amt=struct.unpack('<HH',igen[g*4:g*4+4])
            if op==43: kr=(amt&255,amt>>8)
            if op==53: s=SN[amt]
        if s: print('   ',kr,s)
