import struct,sys
f=open(sys.argv[1],'rb'); d=f.read()
i=d.find(b'phdr'); n=struct.unpack('<I',d[i+4:i+8])[0]
for k in range(n//38-1):
    r=d[i+8+k*38:i+8+(k+1)*38]
    name=r[:20].split(b'\0')[0].decode('latin1'); prog,bank=struct.unpack('<HH',r[20:24])
    print(f'{bank:3d} {prog:3d} {name}')
