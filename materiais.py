"""Síntese de mapas de superfície periódicos em espaço UV. Sem ativos externos."""
import numpy as np, zlib, struct
def textura(nome):
    v,u=np.mgrid[:256,:256]/256.
    a,b=2*np.pi*u,2*np.pi*v
    rng=np.random.default_rng(913)
    n=rng.normal(0,1,u.shape)
    if nome=='Trama':
        f=.81+.067*np.cos(41*(a-b))+.06*np.sin(26*(a+b))+.047*np.sin(69*a+np.sin(74*b))+.062*n
    elif nome=='Canelado':
        f=.69+.18*np.cos(14*a)-.082*np.cos(28*a)+.035*np.sin(71*b+1.82*np.sin(14*a))+.048*n
    elif nome=='Couro':
        g=0
        for j in range(1,9):
            g=g+np.cos(a*rng.integers(2,15)+b*rng.integers(-15,15)+j)
        f=.89-.24*np.exp(-(g*3)**2)+.035*g+.057*n
    elif nome=='Prata':
        f=.87+.075*np.sin(a*6+b*3)+.041*np.cos(99*b)+.028*n
    elif nome=='Seda':
        f=.943+.013*np.cos(a*27+.3*np.cos(b*3))+.025*np.sin(a*52+np.cos(b*2))+.013*n
    else:raise ValueError(nome)
    w=np.clip(f*255,0,255).astype('u1')
    def blk(h,x):return struct.pack('>I',len(x))+h+x+struct.pack('>I',zlib.crc32(h+x))
    raw=b''.join(b'\0'+row.tobytes() for row in w)
    return b'\x89PNG\r\n\x1a\n'+blk(b'IHDR',struct.pack('>IIBBBBB',256,256,8,0,0,0,0))+blk(b'IDAT',zlib.compress(raw,8))+blk(b'IEND',b'')
def mapa(group,P,pp):
    x,y,z=P.T
    name={'Sobretudo':'Trama','Calca':'Trama','Lapelas':'Trama','Gola':'Canelado','Botas':'Couro','Cintura':'Couro','Insignia':'Prata','Cruzes':'Prata','Correntes':'Prata','Cabelo':'Seda','Chifres':'Couro','Braco_left':'Trama','Braco_right':'Trama'}.get(group)
    if name is None:return None,None
    if name=='Seda':
        uv=[]
        for chunk in pp:
            l=len(chunk);k={72:6,180:10,416:16,78:3,1056:44,136:8}.get(l,1)
            uv.append(np.column_stack([np.arange(l)%k/k,(np.arange(l)//k)/(l//k)]))
        return name,np.vstack(uv)
    size={'Trama':14,'Canelado':8.4,'Couro':6,'Prata':3}[name]
    return name,np.column_stack([x+.31*z+.013*y,y+.14*z])/size


def png(rgb):
    """Codifica os mapas RGB gerados pela escultura sem ferramentas externas."""
    w=np.clip(np.round(rgb),0,255).astype('u1')
    def blk(h,x):return struct.pack('>I',len(x))+h+x+struct.pack('>I',zlib.crc32(h+x))
    raw=b''.join(b'\0'+row.tobytes() for row in w)
    return b'\x89PNG\r\n\x1a\n'+blk(b'IHDR',struct.pack('>IIBBBBB',w.shape[1],w.shape[0],8,2,0,0,0))+blk(b'IDAT',zlib.compress(raw,6))+blk(b'IEND',b'')
