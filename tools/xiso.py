# 엑스박스 360 디스크(XDVDFS) 목록 — 읽기만
import struct,sys
P=r'F:\hospi\roms\xbox360 roms\Grand Theft Auto IV (USA) (En,Fr,De,Es,It).iso'
def base(f):
    for b in(0,0xFD90000,0x2080000,0x18300000,0x89D80000):
        f.seek(b+0x10000)
        if f.read(20)==b'MICROSOFT*XBOX*MEDIA':return b
def walk(f,b,sec,size,rel=''):
    f.seek(b+sec*2048);d=f.read(size);st=[0];seen=set()
    while st:
        o=st.pop()
        if o in seen or o+14>len(d):continue
        seen.add(o);l,r,s,n,a,k=struct.unpack_from('<HHIIBB',d,o)
        if l==0xffff:continue
        nm=d[o+14:o+14+k].decode('latin-1')
        if l:st.append(l*4)
        if r:st.append(r*4)
        if a&16:
            if n:yield from walk(f,b,s,n,rel+nm+'/')
        else:yield rel+nm,b+s*2048,n
def files(p=P):
    with open(p,'rb') as f:
        b=base(f);f.seek(b+0x10014);s,n=struct.unpack('<II',f.read(8));return b,sorted(walk(f,b,s,n))
if __name__=='__main__':
    b,L=files();print('시작',hex(b),'파일',len(L),'합',sum(x[2] for x in L))
    for x in L:
        if x[2]>0 and not x[0].lower().endswith('.img') and '/sfx/' not in x[0].lower():print(x[0],x[2])
