"""Eclipse Carmesim • modelo paramétrico em cm. +Y para cima, +Z para a câmera."""
from math import *
import numpy as np, json, struct, random, collections
from scipy.interpolate import CubicSpline,PchipInterpolator
from functools import lru_cache
random.seed(22)
A=np.asarray
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def mix(a,b,t):return (1-t)*a+t*b
def bell(t):return exp(-t*t)
def sat(t):return min(1.,max(0.,t))
def ease(t):t=sat(t);return t*t*(3-2*t)
@lru_cache(None)
def rgb(c):return np.array(list(bytes.fromhex(c)),float)
def col(c):return rgb(c) if isinstance(c,str) else A(c)
def fade(a,b,t):return mix(col(a),col(b),sat(t))
ink='16121f';skin='e6cdd0';silver='cecbdc';coal='191722';cherry='ee1431'
bones={}; parts=collections.defaultdict(list);arms={}
def bone(n,pos,parent=None):
    bones[n]=(A(pos,float),parent)
def side(s):return 'left' if s==1 else 'right'
bone('hips',(0,96,0));bone('spine',(0,106,0),'hips');bone('chest',(0,129,0),'spine')
bone('upperChest',(0,143,0),'chest');bone('neck',(0,154,0),'upperChest');bone('head',(0,162,0),'neck')
for s in (-1,1):
    p=side(s)
    bone(p+'UpperLeg',(s*9.1,96,0),'hips');bone(p+'LowerLeg',(s*10.2,54,1),p+'UpperLeg')
    bone(p+'Foot',(s*10.8,10,-1),p+'LowerLeg');bone(p+'Toes',(s*10.8,4,11),p+'Foot')
    bone(p+'Shoulder',(s*5.5,151,0),'upperChest')
    bone(p+'UpperArm',(s*19.6,148,0),p+'Shoulder');bone(p+'LowerArm',(s*19.6,116,0),p+'UpperArm')
    bone(p+'Hand',(s*19.6,89,0),p+'LowerArm')
    bone(p+'Drop',(s*6.96,164.6,1),'head')
    bone(p+'Fringe',(s*6,174,5.6),'head');bone(p+'Tail',(s*12,103,-6),'hips')
for i in range(6):
    a=1.0+i*(2*pi-2)/5
    bone('Lock'+str(i),(7.11*sin(a),174.5,7.7*cos(a)-1.7),'head')
bone('Bang',(0,177,9.5),'head');bone('Chain',(0,151,9),'upperChest')
def rows(P,C,B,M=None,F=None,closed=False,shade=.0,flip=False):
    P=A(P,float);shape=P.shape
    if F is None:
        n,k=shape[:2]; ix=np.arange(k if closed else k-1)
        a=(np.arange(n-1)[:,None]*k+ix).ravel()
        b=a+1 if not closed else (np.arange(n-1)[:,None]*k+(ix+1)%k).ravel()
        F=np.vstack((np.stack((a,b,b+k),1),np.stack((a,b+k,a+k),1)))
    F=A(F,int);P=P.reshape(-1,3)
    if flip:F=F[:,::-1]
    C=col(C);C=np.broadcast_to(C,(len(P),3)) if C.ndim==1 else C.reshape(-1,3)
    if shade:
        f=P[F]; raw=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);N=np.zeros_like(P)
        for l in range(3):np.add.at(N,F[:,l],raw)
        N=unit(N)
        light=(N@[-.37,.74,.56])[:,None]
        C=C*(1+shade*(.65*light+.35*np.tanh(7*(light+.1))-.18))
    if callable(B): B=[B(*v) for v in P]
    elif isinstance(B,str) or isinstance(B,tuple):B=[B]*len(P)
    MM={}
    for name,v in (M or {}).items():
        MM[name]=A([v(*p) for p in P] if callable(v) else v).reshape(-1,3)-P
    parts[group].append([P,C,B,MM,F])
def sweep(points,r,c,b=None,m=None,n=0,k=7,shade=.16,axis=None,flat=1):
    base=A(points,float)
    if n:
        t=np.linspace(0,1,n);P=CubicSpline(np.linspace(0,1,len(base)),base,bc_type='natural')(t)
    else:P=base;t=np.linspace(0,1,len(P))
    T=unit(np.gradient(P,axis=0))
    if axis is None:axis=np.eye(3)[np.argmin(np.max(abs(T),axis=0))]
    X=unit(np.cross(T,axis));Y=np.cross(T,X)
    ang=np.arange(k)*2*pi/k
    R=A([r(u) for u in t]) if callable(r) else np.broadcast_to(r,(len(P),))
    P=P[:,None,:]+R[:,None,None]*(X[:,None,:]*np.cos(ang)[None,:,None]+flat*Y[:,None,:]*np.sin(ang)[None,:,None])
    C=[[col(c(u,v)) for v in ang] for u in t] if callable(c) else c
    rows(P,C,b or joint,m,closed=True,shade=shade)
def ellipse(x,y,z,a,h,d,c,b=None,m=None,N=10,K=16,shade=.11):
    t=np.linspace(-pi/2+.001,pi/2-.001,N)[:,None];q=np.arange(K)*2*pi/K
    P=np.stack(np.broadcast_arrays(x+a*np.cos(t)*np.sin(q),y+h*np.sin(t),z+d*np.cos(t)*np.cos(q)),axis=2)
    C=[[col(c(*v)) for v in row] for row in P] if callable(c) else c
    rows(P,C,b or joint,m,closed=True,shade=shade)
def loft(data,c,b=None,m=None,K=36,powr=1,adjust=None,shade=.16):
    # y, raio horizontal, profundidade, centro de z, centro de x
    P=[];C=[]
    for item in data:
        y,w,d,z,x=(list(item)+[0,0])[:5]; row=[]; cr=[]
        for i in range(K):
            a=i*2*pi/K; v=(x+w*copysign(abs(sin(a))**powr,sin(a)),y,z+d*copysign(abs(cos(a))**powr,cos(a)))
            row.append(adjust(*v,a) if adjust else v)
            if callable(c):cr.append(col(c(*v,a)))
        P.append(row);C.append(cr)
    rows(P,C if callable(c) else c,b or joint,m,closed=True,shade=shade)
def cub(center,size,c,b=None,m=None):
    x,y,z=center;a,h,d=A(size)/2
    loft([(y-h,.01,.01,z,x),(y-h,a,d,z,x),(y+h,a,d,z,x),(y+h,.01,.01,z,x)],c,b,m,K=8,powr=.06,shade=.21)
def line(P,r,c,b=None,m=None,n=14,k=5,shade=.05):
    sweep(P,lambda u:r*(.018+sin(pi*u)**.63),c,b,m,n,k,shade)
def blend(b1,b2,x): return (b1,b2,float(sat(x)))
def facez(x,y):
    w,f,d,cen=profile(max(158.39,min(181.69,y)))
    t=max(.0001,1-(abs(x)/w)**2.40)**.50
    return cen+f*t+relief(x,y)
def relief(x,y):
    return (.52*bell(x/1.22)*bell((y-166.74)/2.29)+1.18*bell(x/.95)*bell((y-165.15)/.835)
      +.188*bell((abs(x)-.64)/.4)*bell((y-164.68)/.329)
      +.41*bell(x/2.04)*bell((y-162.65)/1.04)-.44*bell((abs(x)-3.45)/2.05)*bell((y-169)/1.13)
      +.22*bell((abs(x)-4.42)/2.4)*bell((y-166.9)/1.44)-.13*bell(x/1.77)*bell((y-161.37)/.48))
profile=PchipInterpolator([158.39,158.54,158.77,159.49,160.65,162.3,164,166.7,169.4,171.5,174.5,177,179.6,181.1,181.7],
[[.06,.10,.11,6.78],[.81,1.05,1.37,6.38],[1.21,1.61,1.72,6.13],[2.09,2.86,2.28,5.12],[3.54,4.59,4.59,3.45],[5.1,6.23,6.83,2.01],[6.09,7.25,8.58,.93],[7.27,8.25,9.3,.23],[7.81,8.67,9.65,0],[7.87,8.92,9.66,-.05],[7.8,8.63,9.34,-.04],[7,7.8,8.24,-.1],[5.4,6.5,6.6,-.22],[3,3.44,3.44,-.39],[.18,.22,.22,-.47]])
group='Rosto';joint='head'
PELE='dfc7cb'
MEIA='b8919b'
def tom(a):
    return fade(PELE,MEIA,.84*ease((a-.64)/1.09))
def jaw(x,y,z):
    f=ease((163-y)/3.94)*ease((z+3)/8)
    return (x,y-.84*f,z-.33*f)
ys=np.unique(np.r_[np.linspace(158.39,181.69,44),158.46,158.53,158.66,158.83,159.05,np.linspace(161.23,170.55,36)])
angles=np.r_[np.linspace(-pi,-1.35,18,endpoint=False),np.linspace(-1.35,1.35,103),np.linspace(1.35,pi,19)[1:]]
P=[];uv=[]
for y in ys:
    w,f,d,cen=profile(y)
    x=w*np.sin(angles)
    z=np.where(np.cos(angles)>0,cen+f*np.maximum(0,1-(abs(x)/w)**2.4)**.5+np.array([relief(a,y) for a in x]),cen+d*np.cos(angles))
    P.append(np.stack([x,y+0*x,z],axis=1))
    uv.extend([[a/(2*pi)+.5,np.clip((y-158.5)/23.25,.0008,.999)] for a in angles])
rows(P,'ffffff',joint,{'aa':jaw})
import retrato
atlas={'Rosto':(retrato.pintura(profile),A(uv))}
group='Pele'
def onface(points,r,c,m=None,off=.033,n=18):
    S=CubicSpline(np.linspace(0,1,len(points)),points,bc_type='natural')(np.linspace(0,1,n))
    line([(x,y,facez(x,y)+off) for x,y in S],r,c,m=m,n=0)
for s in [-1,1]:
    # Concha, hélice e anti-hélice num plano oblíquo entre a bochecha e a nuca.
    def ear(u,v,d):return ((7.705+.68*u+.732*d+.156*v)*s,166.19+v,1.54-.732*u+.68*d)
    base=[(.06,-2.12),(.74,-1.71),(1.22,-.56),(1.42,.67),(1.21,1.73),(.44,2.18),(-.5,2.01),(-1.22,1.47),(-1.43,.34),(-1.2,-1.18),(-.82,-1.91),(.06,-2.12)]
    loop=CubicSpline(np.linspace(0,1,len(base)),base,bc_type='periodic')(np.arange(40)/40)
    shells=[(.002,-.90,'ad7482'),(.83,-.59,'bc8992'),(1,-.11,'713946'),(1,.09,'925968'),(.963,.17,'e1b7b8'),(.893,.27,'f1cfd0'),(.78,.28,'c3898f'),(.73,.23,'7d4854'),(.59,.105,'995966'),(.38,.106,'865364'),(.001,.15,'643542')]
    rows([[ear(x*r,y*r,d+.25*ease((-y-.98)/.79)) for x,y in loop] for r,d,c in shells],[[fade(c,'c6989f',.73*ease((-y-.55)/.87)) for x,y in loop] for r,d,c in shells],joint,closed=True,flip=s<0)
    for pts,rad,tone in [([(-.64,-1.29),(.04,-.95),(.45,-.46),(.36,.32),(.05,.75),(-.24,1.38)],.20,'dc9fa7'),([(.32,.25),(.04,1.04),(.58,1.35)],.105,'e6aeb2'),([(-.84,.05),(-.38,-.06),(-.22,-.59),(-.58,-.89)],.19,'c58590'),([(-.39,-1.14),(.35,-.71),(.59,-.28)],.039,'683645')]:
        line([ear(x,y,.38) for x,y in pts],rad,tone,shade=.145)
    onface([(s*.26,164.31),(s*.53,164.54),(s*.83,164.51)],.054,'653745')
onface([(.102,165.76),(.113,165.36),(.14,165.16)],.034,'fff4ef')
ellipse(4.82,167.57,facez(4.82,167.57)+.032,.102,.101,.06,ink,N=6,K=8)
# O contorno e a íris partilham a parametrização da fenda palpebral.
for s in [-1,1]:
    group='Olho_'+side(s);blink='blink'+side(s).title()
    def lines(u):
        arch=sin(pi*min(1,max(0,u)))**.78
        center=168.54+.73*u
        return center-.685*arch,center+.375*arch
    def eye(u,v,off=0):
        x=s*(1.71+4.32*u); low,high=lines(u)
        y=mix(low,high,v*.5+.5)
        z=facez(x,y)+.058+sin(pi*u)*(.147-.037*v*v)
        return A([x,y,z+off])
    def closed(u):return 168.51+.68*u-.482*sin(pi*u)
    def shut(x,y,z):
        u=(abs(x)-1.71)/4.32;h=closed(u)
        return (x,h+(y-h)*.0001,facez(x,h)-.018)
    def surprise(x,y,z):
        u=(abs(x)-1.71)/4.32
        h=y+.84*(y-(168.25+.84*u))
        return (x,h,z+facez(x,h)-facez(x,y))
    eyeM={blink:shut,'surprised':surprise}
    def patch_eye(off,c,m):
        u=np.linspace(.0001,.9999,39); vs=np.linspace(-1,1,9)
        rows([[eye(t,v,off) for t in u] for v in vs],[[col(c(t,v)) for t in u] for v in vs],joint,m,flip=s<0)
    patch_eye(0,lambda t,v:fade('f5e8e7','613847',.86*ease((v+.67)/1.51)+.71*abs(2*t-1)**2),eyeM)
    group='Esclera_'+side(s)
    patch_eye(.018,lambda t,v:fade('0d0813','55071b',.24*(1-v)*.5),eyeM)
    group='Iris_'+side(s)
    cx=3.55*s; cy=168.702
    def ipoint(x,y,offset):
        u=(abs(x)-1.71)/4.32;lo,hi=lines(u)
        h=max(lo+.019,min(hi-.019,y))
        return [x,h,facez(x,h)+.236+offset-.021*((x-cx)**2+(h-cy)**2)]
    def disk(rr,colour,off,dx=0,dy=0,diamond=0):
        ang=np.arange(48)*pi/24
        def radius(t):return 1/(abs(sin(t))+abs(cos(t))) if diamond else 1
        raw=A([[(cx+dx+rx*cos(t)*radius(t),cy+dy+ry*sin(t)*radius(t)) for t in ang] for rx,ry in rr])
        def move(x=0,y=0):
            return A([[ipoint(a+x,b+y,off) for a,b in row] for row in raw])
        M={blink:shut,'lookLeft':move(.67,0),'lookRight':move(-.67,0),'lookUp':move(0,.196),'lookDown':move(0,-.194),'surprised':move(0,.062)}
        rows(move(),[[col(colour(j,t)) for t in ang] for j in range(len(rr))],joint,M,closed=True,flip=True)
    def iridescente(j,t):
        red=['290316','64011c','a6071e','d91125','ff1a2a','ff5260','940214','200513','110614'][j]
        tone=fade(red,'230516',.89*ease((sin(t)+.55)/1.48)+.078*cos(16*t)+.16*sin(7*t+.5))
        return fade(tone,'ff6f69',.3*bell((sin(t)+1)/.42)*bell((j-5)/1.55))
    disk([(r,r*.866) for r in [.001,.23,.32,.421,.51,.586,.663,.702,.741]],iridescente,0)
    disk([(.001,.001),(.124,.281),(.144,.302),(.169,.351),(.195,.393)],lambda j,t:['18091b','120510','ff3134','ff998a','ed1024'][j],.016,diamond=1)
    for dx,dy,r,c in [(-.24,.22,.069,'fff2ec'),(-.37,.127,.028,'ffdace'),(.381,-.23,.041,'ffede4'),(.33,-.307,.018,'ff9b99')]:
        disk([(.001,.001),(r,r*.89)],lambda j,t:c,.035,dx,dy)
    group='Tracos_'+side(s)
    def lid(x,y,z):
        u=(abs(x)-1.71)/4.32
        h=closed(u)+(y-lines(min(1,max(0,u)))[1])*.69
        return (x,h,facez(x,h)+.155)
    for v,width,c in [(1,.125,'190b16'),(-1,.04,'582734')]:
        points=[eye(t,v,.191 if v==1 else .145) for t in np.linspace(.0001,.9999,43)]
        if v==1:points.extend([(6.38*s,169.53,facez(6.38,169.53)+.12)])
        sweep(points,lambda t:width*(sin(pi*t)**.64+.065)*(.68+.93*t),c,m={blink:lid if v==1 else shut,'surprised':surprise},shade=0,k=8)
    for j in range(5):
        x,y,z=eye(.68+.064*j,1,.188)
        off=.48+.089*sin(j*.98)
        line([(x,y,z),(x+.26*s,y+.13,facez(x+.26*s,y+.13)+.21),(x+off*s,y+.24+.062*j,facez(x+off*s,y+.24+.062*j)+.15)],.047+.008*cos(j),ink,m={blink:lid,'surprised':surprise},n=8)
    onface([(s*1.68,168.97),(s*2.85,169.78),(s*4.91,169.94),(s*5.88,169.79)],.037,'743f49',{blink:lambda x,y,z:(x,y-.47,z-.1)})
    onface([(s*1.97,168.41),(s*3.68,168.05),(s*5.24,168.45),(s*5.84,169.03)],.022,'9b565b',{blink:shut,'surprised':surprise},.058)
    for j in range(6):
        x,y,z=eye(.52+.065*j,-1,.138)
        line([(x,y,z),(x+(.018+.024*j)*s,y-.117,z-.054),(x+.043*s*(j+1),y-.23+.047*sin(j*3.6),z-.1)],.023,'4b2331',m={blink:shut,'surprised':surprise},n=5,k=5)
    group='Sobrancelha_'+side(s)
    def brow(d):return lambda x,y,z:(x,y+d(abs(x)),facez(x,y+d(abs(x)))+z-facez(x,y))
    bm={'surprised':brow(lambda x:.91),'angry':brow(lambda x:(x-4.55)*.245),'happy':brow(lambda x:.26),'brow'+side(s).title():brow(lambda x:.63)}
    def browline(t):
        return s*(1.19+5.17*t),169.61+1.1*(1-(1-t)**2)-.17*t**6
    P=[];C=[]
    for v in np.linspace(-1,1,8):
        R=[];Q=[]
        for t in np.linspace(0,1,47):
            x,y=browline(t)
            y+=v*.263*(.27+.95*sin(pi*t)**.55)*(1-.51*t)
            R.append((x,y,facez(x,y)+.112))
            Q.append(fade('130d16','503545',.27+.24*v+.13*cos(72*t+v*2.44)))
        P.append(R);C.append(Q)
    rows(P,C,joint,bm,flip=s<0)
    for j in range(19):
        t=j/23
        x,y=browline(t)
        onface([(x-.04*s,y-.136),(x+.32*s,y+.045),(x+s*(.54+.16*t),y+.28+.125*cos(j*1.37)-.052*t)],.022,'2c1c29' if j%3 else '614452',bm,.14,n=7)

group='Labios'
def lip(u,v):
    x=2.231*u;y=162.61-.09*u*u+(.087*v+.071-.087*bell(u/.29))*(1-u*u)
    return A([x,y,facez(x,y)+.085])
def mouth(x,y,z,dy,dx=0):
    return (x+dx,y+dy,z+facez(x+dx,y+dy)-facez(x,y))
def lipM(v):
    def st(x,y,z):return .581*(abs(x)/2.23)**1.9-.111
    def aa(x,y,z):
        f=max(0,1-(x/2.25)**2)**.69
        return mouth(x,y,z,(v*.97-.692)*f,-.088*x)
    return {'aa':aa,
        'happy':lambda x,y,z:mouth(x,y,z,st(x,y,z)+.108*v*max(0,1-(x/2.24)**2),.176*x),
        'angry':lambda x,y,z:mouth(x,y,z,-.45*st(x,y,z)),
        'ou':lambda x,y,z:mouth(x,y,z,v*.335*(1-(x/2.25)**2),-.447*x)}
U=np.linspace(-1,1,55)
def lipgrid(P,V,c):
    mm={k:[[lipM(v)[k](*p) for p in row] for v,row in zip(V,P)] for k in lipM(0)}
    rows(P,c,joint,mm)
V=np.linspace(-1,1,13)
P=[[lip(u,v)+[0,0,.065*(1-v*v)*(1-u*u)] for u in U] for v in V]
lipgrid(P,V,[[fade('260f1f','b44556',ease((.21-v)/1.02)*ease(1.6-abs(u)*2.3)) for u in U] for v in V])
for s in [-1,1]:
    P=[];C=[];V=np.linspace(0,1,8)
    for t in V:
        R=[];CC=[]
        for u in U:
            x,y,z=lip(u,s);q=y+s*t*(1-u*u)*(.79 if s==-1 else .374+.193*(1-bell(u/.252)))
            R.append((x,q,facez(x,q)+.101-.089*t+.036*sin(t*pi)))
            pal=(['4e1d28','864451','aa6169','b7737b','b5767e','c1878e','cf9fa3','ddbdc1'] if s>0 else ['6f3545','ad6771','c37e85','cc9095','d59695','d7a3a6','d9adb1','dfbdbf'])
            CC.append(fade(pal[round(t*7)],'7f394c',.42*ease((abs(u)-.59)/.4)))
        P.append(R);C.append(CC)
    lipgrid(P,[s]*len(P),C)
    sweep([lip(u,s)+[0,0,.057] for u in U],lambda t:.034+.019*cos(t*2*pi),'32111e',m=lipM(s),k=6,shade=.0)
for x1,x2 in [(-.695,-.237),(-.14,.094),(.432,.681)]:
    line([(x,162.281+.026*x*x,facez(x,162.281)+.136) for x in np.linspace(x1,x2,6)],.023,'ffe2d9',m=lipM(-1),n=6)
# Arcada superior contínua com incisivos diferenciados e presas sobrepostas.
P=[];C=[]
for t in (0,.33,.79,1):
    rp=[];cl=[]
    for u in np.linspace(-.787,.787,57):
        x,y,z=lip(u,1)
        q=y-.036-.048*t*(1-.84*u*u)
        rp.append((x,q,facez(x,q)+.164))
        cl.append(fade('836673','fff6f0',.86-.46*abs(u)-.13*cos(7.69*u*pi)-.22*bell(t/.31)))
    P.append(rp);C.append(cl)
lipgrid(P,[1,.963,.861,.826],C)
group='Presas'
for s in [-1,1]:
    x=s*1.27;y=lip(x/2.231,1)[1]-.021;z=facez(x,y)+.207
    loft([(y-.225,.007,.007,z+.01,x-.044*s),(y-.045,.141,.033,z,x),(y,.15,.049,z,x),(y+.015,.026,.022,z,x)],'fff7f5',m={**lipM(1),'Eclipse':lambda a,h,b:(a+(a-x)*.36,h-1.94*max(0,y-h),b+.027)},K=10)
group='Garganta';joint='neck'
def nw(y):return 4.89+.043*(y-157)+.24*max(0,155-y)
def nz(x,y):return .08+nw(y)*sqrt(max(.001,1-(x/nw(y))**2))
def neckskin(x,y,z,a):
    a=min(a,2*pi-a)
    v=tom(a)
    # Sombra da mandíbula e luz rebatida sobre os tendões laterais.
    h=156.94+.77*abs(x)+.12*max(0,3.1-z)
    front=ease((4.4+z)/5.56)
    v=fade(v,'936672',(.25+.41*ease((y-h+.54)/2.19))*front)
    v=fade(v,'583440',.61*ease((y-h-.15)/.33)*front)
    v=fade(v,'986673',.47*bell((abs(x)-(2.19+.35*(y-155)))/.432)*ease((y-154.58)/1.55)*front)
    v=fade(v,'f8d8d0',.46*bell((abs(x)-(2.73+.35*(y-155)))/.32)*front)
    v=fade(v,'f0d5d0',.26*bell((abs(x)-1.51)/1.48)*bell((y-155.5)/1.29))
    return fade(v,'795363',.47*ease((155.42-y)/1.02))
def neckweight(x,y,z):
    return blend('neck','head',.82*ease((y-157.1)/6.91))
loft([(y,nw(y),nw(y),.08) for y in np.linspace(153.38,165.87,54)],neckskin,neckweight,K=72,shade=.0)
def tattoo(coords,r,c,s,fac=False):
    def bury(x,y,z):return (.33*x,y+.89,0.0)
    pts=CubicSpline(np.linspace(0,1,len(coords)),coords,bc_type='natural')(np.linspace(0,1,13))
    line([(s*x,y,(facez if fac else nz)(s*x,y)+(.096 if c!=ink else .035)) for x,y in pts],r,c,b=joint if fac else neckweight,m={'Ocultar':bury} if fac else None,n=0,shade=0)
for s in [-1,1]:
    for coords,r in [([(0,158.11),(.18,156.37),(.74,155.72),(0,154.83)],.109), ([(0,154.83),(1.46,156.14),(3.74,157.29),(4.86,158.55)],.125), ([(2.52,156.65),(3.21,157.58),(3.49,159.82)],.086), ([(1.92,154.52),(2.46,155.94),(3.87,156.99)],.075), ([(2.4,156.74),(1.74,157.42),(1.52,158.12)],.051), ([(3.65,157.31),(4.23,157.43),(4.66,157.31)],.06)]:
        tattoo(coords,r,ink,s)
        if r>.10:tattoo(coords,.063,'ff1e33',s)
    group='Marca';joint='head'
    for coords,r in [([(4.1,161.5),(4.5,163.36),(5.7,165.44),(6.23,167.3)],.09), ([(3.04,166.48),(3.85,165.77),(5.42,164.95),(5.96,163.94)],.066), ([(4.54,163.54),(4.88,164.7),(4.8,165.54)],.047), ([(5.44,165.12),(5.26,166.48),(5.7,167.39)],.06), ([(3.72,163.9),(4.38,163.54),(5.09,162.58)],.045), ([(4.99,164.28),(5.86,164.95),(6.43,165.66)],.058)]:
        tattoo(coords,r,ink,s,True)
        if r>.061:tattoo(coords,.036,'ff253b',s,True)
    group='Garganta';joint='neck'
group='Rubi'
joint='neck'
loft([(y,a,.066,nz(0,y)+.052,0) for y,a in [(154.82,.02),(155.59,.39),(155.69,.555),(155.84,.32),(156.81,.01)]],'ff2033',shade=.12,K=10)
group='Cruzes'
for s in [-1,1]:
    joint=side(s)+'Drop'; x=s*7.2
    sweep([(x+s*.127*cos(a),164.04+.83*sin(a),1.69+.66*cos(a)) for a in np.linspace(0,2*pi,26)],.094,silver,k=8,shade=.38)
    for sc,z,c in [(1.,2.23,'d7d2e2'),(.71,2.32,'13101c')]:
        w=.227*sc
        loft([(159.45+(1-sc)*.72,.005,.005,z,x),(160.33,w,.057,z,x),(163.16,w,.062,z,x),(163.21,.001,.01,z,x)],c,K=8,powr=.08,shade=.16)
        cub((x,162.02,z), (1.54*sc**.48,.413*sc,.13),c)
    sweep([(x+.178*cos(a),163.23+.26*sin(a),2.29) for a in np.linspace(0,2*pi,15)],.06,silver,k=6,shade=.32)

# Each lock is a shaped, ridged spindle in a moving radial frame.
group='Cabelo';joint='head'
ellipse(0,173.21,-.73,8.67,9.64,9.21,'8e879f',N=24,K=44)
def hair(P,w,black=0,dir=(0,0,1),bind='head',depth=.42,lit=1,loose=False):
    spline=CubicSpline(np.linspace(0,1,len(P)),P,bc_type='natural')
    ts=np.linspace(0,1,(12 if w<.41 else 18) if loose else (17 if w<.56 else 26))
    V=spline(ts);T=unit(spline(ts,1))
    if not loose and w>.38:
        V[:,0]+=np.sign(V[-1,0])*.47*ts**3*(1.0 if abs(V[-1,0])>4.9 else .22)
        V[:,1]-=.58*ts**4
    X=unit(np.cross(T,dir));Y=unit(np.cross(X,T))
    pp=[];cc=[];bb=[];mm=[]
    start=random.uniform(.68,.82); phi=random.uniform(0,6)
    for i,t in enumerate(ts):
        row=[];colors=[]
        radius=w*(sin(t*pi)**1.07*(1.49-1.06*t)+.006)
        if isinstance(black,float) and black>0:start=black
        for a in np.arange((6 if w<.41 else 10) if loose else (8 if w<.56 else 16))*(2*pi/((6 if w<.41 else 10) if loose else (8 if w<.56 else 16))):
            x=cos(a);y=sin(a)
            v=V[i]+radius*(X[i]*x+Y[i]*depth*.687*y*(1-.15*sin(pi*abs(x)*1.11)))
            row.append(v);bb.append(blend('head',bind,ease((t-.15)/.73)) if bind!='head' else 'head')
            f=t**2; mm.append(v+[.11*v[0]*f,1.11*f+.6*sin(4*t+phi)*f,.18*f*v[2]*.35])
            # Incidência da luz em planos, com reflexo interrompido pelas fibras.
            high=.376+.11*sin(3*x+phi)+.017*cos(11*x+phi)
            shade=.51+.23*y-.286*abs(x)**3+.047*x-.287*t**3+.088*sin(2*t*pi+phi)+.09*cos(6*x+phi+.6*t)
            shade+=.36*bell((t-high)/.061)*max(0,y)+.15*bell((t-.315)/.22)
            shade+=.089*sin(18*x+phi+1.8*t)+.109*cos(9*x+4*t+phi)
            shade-=.16*ease((t-.79)*7)
            color=fade('514964','fffeff',shade*lit)
            if y<-.05:color=fade(color,'514b64',.46)
            if black:
                amount=ease((t-start+.052+.042*sin(x*3+phi))/.152)
                color=fade(color,fade('080813','453e55',.42*y+.24*sin(x*9)),amount)
            if abs(x)>.999:color=fade(color,'21192d',.77)
            colors.append(color)
        pp.append(row);cc.append(colors)
    rows(pp,cc,bb,{'Eclipse':mm},closed=True,flip=True)
    if not loose and w>.55:
        # Faceted highlight and narrow split strand along the volume.
        for j in (0,1):
            pp=[];cc=[];bb=[];mm=[]
            for i,t in enumerate(ts):
                base=(-.52 if j==0 else .48)+.24*cos(3.6*t+phi)
                radius=w*(sin(t*pi)**1.07*(1.49-1.06*t)+.006)
                rr=[];cols=[]
                for o in (-1,0,1):
                    x=base+o*(.007+.056*sin(pi*t)**.79)
                    y=sqrt(max(.0,1-x*x))
                    v=V[i]+radius*(X[i]*x+Y[i]*depth*.78*y*(1-.15*sin(pi*abs(x)*1.11)))+Y[i]*.023*sin(t*pi)
                    rr.append(v)
                    bb.append(blend('head',bind,ease((t-.15)/.73)) if bind!='head' else 'head')
                    f=t*t;mm.append(v+[.11*v[0]*f,1.11*f+.6*sin(4*t+phi)*f,.18*f*v[2]*.35])
                    c=fade('9691ab','ffffff',.15+.74*bell((t-.38)/.32)) if j==0 else fade('5d536b','cbc6de',.42+.34*sin(8*t+phi))
                    if black:c=fade(c,'211e31',ease((t-start+.11)/.15))
                    cols.append(c)
                pp.append(rr);cc.append(cols)
            rows(pp,cc,bb,{'Eclipse':mm})

# Back and silhouette, from nape to crown.
# Occipital coverage and tapered locks at the nape. Gravity controlled by sector.
for j,a in enumerate(np.linspace(1.71,4.57,11)):
    s=sin(a);c=cos(a)
    bind='Lock'+str(round((a-1)*5/(2*pi-2)))
    points=[(s*r,y,c*r*1.12-1.04) for r,y in [(8.44,173.91),(8.52,169.97),(7.94,166.48),(7.22,163.88),(6.14,161.35+.91*cos(j*2)),(5.55+sin(j),159.6+.94*sin(j*4.2))]]
    hair(points,1.53+.31*sin(j*2),.66 if j%3!=0 else 0,(s,.11,c),bind,.61,.77,True)
for j,a in enumerate(np.linspace(1.57,4.71,11)):
    s,c=sin(a),cos(a);w=.17*sin(a*5)
    bind='Lock'+str(round((a-1)*5/(2*pi-2)))
    hair([(s*6.2,181,c*7-1),(s*9.01,177.83,c*9.5-1),(s*9.88,174.91,c*10.71-1),(sin(a+w)*10.29,171.66+sin(2*j),cos(a+w)*10.71-1.24),(sin(a+1.42*w)*11,170.22+1.4*sin(j),cos(a+1.42*w)*11.84-1.3)],1.19,.83 if j%3==0 else 0,(s,.1,c),bind,.53,.93,True)
# Mechas em camadas sobre a curva do crânio, inclinadas para revelar as orelhas.
for layer,(count,start,end,width) in enumerate([(16,1.22,2.73,1.81),(19,.67,2.11,1.91),(19,.28,1.62,2.21),(14,.0,1.06,2.47)]):
    for j,a in enumerate(np.linspace(1.19 if layer<2 else .67,2*pi-(1.19 if layer<2 else .67),count)):
        v=random.uniform(-.16,.13);L=end+v
        pts=[];sn=sin(a);cs=cos(a)
        for t in np.linspace(0,1,7):
            phi=start+(L-start)*t
            ang=a+.06*sin(pi*t)+v*t+.33*t*t*sn
            if layer>=1:
                ang+=sn*(.13+.055*layer)*t*t
                ang-=sn*(.155+.07*layer)*sin(t*pi)
            if layer==0 and cs>.28:ang=a+.59*sn*t
            r=8.93+layer*.63+.22*cos(v*15)+.13*sin(3*j)+.29*t
            rho=sin(min(phi,1.70))*r
            h=173.27+(10.22+.39*layer)*cos(phi)
            if phi>1.7:rho-=(phi-1.7)*3.29
            if layer==0:h-=2.09*t
            rho+=(1.49+v*2.55)*(t**4)*(.45 if layer==0 else 1)
            h+=1.36*t**5 if layer>0 else .12
            if layer>=2:
                h-=.98*t*t+.58*sin(j*2.1)*t**3
                rho+=.44*sin(t*pi)
            pts.append((sin(ang)*rho,h,cos(ang)*rho*1.073-1.05))
        hair(pts,width*random.uniform(.84,1.11),int(layer<2 and random.random()<.48),dir=(sn,.34 if layer>1 else 0,cs),depth=.41,lit=.77+.071*layer,loose=True,bind='Lock'+str(max(0,min(5,round((a-1)*5/(2*pi-2))))))
# As faixas mais longas cobrem as junções no topo e viram em direção à nuca.
seed_frente=random.getstate()
for side_ in [-1,1]:
    for j in [0,2,4]:
        r=j*.91
        l=[(1.9,184.19,1.9-r*.72),(5.55,183.31-.41*j,1.34-r),(8.92+.29*j,180.2-.76*j,.47-r),(10.64+.26*j,178.2-.89*j,-2.21-r),(10.79+.05*j,176.55-.79*j,-5.71-r),(9.87-.28*j,177.85-.96*j,-9.73-.55*r)]
        d=(side_*.91,.49,-.36)
        for f in [0,1]:
            points=[(side_*(x+.13*f),y+f*.46,z+.31*f) for x,y,z in l]
            hair(points,1.22-j*.078 if f==0 else .145,j==4 and f==0,d,side(side_)+'Fringe' if j==0 else ('Lock4' if side_<0 else 'Lock1'),.48,.999-.056*j,True)
random.setstate(seed_frente)
# Sculpted fringe and sideburns. The part sits above the left eyebrow.
for s in [-1,1]:
    t=side(s)+'Fringe'
    def flank(P,w,black=0,depth=.43):hair([(x*s,y,z) for x,y,z in P],w,black,(s*.53,.13,1),t,depth)
    flank([(6,176,5.8),(7.28,172.9,4.6),(7.17,168,5.14),(5.88,165.43,5.09),(3.75,164.1,6.22)],.98,.62)
    flank([(5.4,176,5.3),(6.74,172.3,5.36),(7.2,168.6,5.88),(5.3,166.89,6.46),(3.9,166.15,7.03)],1.02,.74)
    flank([(6,175.6,5.2),(7.16,171.7,4.87),(6.84,168.6,5.23),(5.65,165.57,5.64),(4.08,164.29,6.69)],.77,.7)
    flank([(4.88,178,5.36),(7.53,174.11,5.2),(8.39,171.2,4.25),(9.58,169.26,3.77),(10.6,168.66,3.01)],1.49,.81)
    flank([(3.62,180,5.75),(5.99,176.77,6.62),(6.63,172.91,6.38),(7.69,170.3,5.74),(9.13,168.92,4.79)],1.35)
    flank([(3.9,179.44,6.3),(5.6,177.23,7.99),(7,174.24,7.12),(9.4,172.11,5.12),(11.6,171.61,3.8)],1.19,.67)
    flank([(2.1,182.1,4.8),(4.82,180.6,6.33),(7.11,176.61,6.44),(9.69,174.19,4.95),(12,174.83,3.56)],1.61)
    flank([(1.5,182.7,3.35),(5.6,181,4.84),(9.8,176.45,2.3),(11.05,173.2,1.02),(10.21,170.11,.36)],1.06,.74)
    flank([(6.56,177.36,3.27),(8.67,173.71,2.99),(9.17,169.45,2),(8.71,166.42,1.66),(9.67,165.72,1.28)],.94,.64)
    flank([(6.4,171,-2),(8.36,167,-1.63),(7.01,163,-2),(6.24,160.3,-2.32),(7.64,159,-2.87)],.97)
    flank([(4.31,169,-5),(6.92,164,-4.6),(5.52,160.47,-4.58),(5.54,158.28,-4.22),(7,157,-3.34)],1.17)
    flank([(5,179.1,5.7),(6.78,177.94,6.54),(8.4,176,6.38),(10.2,175.33,4.7),(11.35,175.8,4.99)],.17)
    flank([(5.4,177,6),(6.37,173.65,7.57),(7.76,170.03,6.63),(9.98,168.33,5.02)],.218)
def bang(P,w,b=0,dep=.4):hair(P,w,b,(0,.18,1),'Bang',dep)
for j in range(8):
    q=1 if j<4 else -1
    off=j%4
    bang([(2.22,174.04+.1*off,8.7),(2.22+q*(.7+.28*off),175.42+off*.78,9.17),(2.23+q*(2+.29*off),174.62+off*1.2,8.84),(2.22+q*(3.24+.24*off),172.25+.74*off,7.91)],.76)
bang([(2.6,179.63,6.1),(.6,179.71,9),(-2.69,177.15,9.55),(-4.62,173.64,8.83),(-5.32,169.81,8.06)],1.04)
bang([(2.5,181.62,4.83),(.5,182,7.84),(-4.3,179.08,8.16),(-6.93,174.42,7.82),(-9.63,172.87,6.34)],1.46,.72)
bang([(2.31,179.9,6.52),(1,178.3,9),(-.88,175.81,9.85),(-.33,170.43,9.52),(-1.47,167.32,8.96)],.97)
bang([(2.2,176.11,8.66),(3.26,176.59,9.44),(4.11,174.83,9.28),(4,172.43,8.99),(2.69,169.97,8.73)],.694)
bang([(2.2,177.55,8.07),(3.17,178.82,9.28),(4.9,177.36,9.41),(5.59,174.2,8.63),(5.61,169.32,7.41)],1.16)
bang([(2.27,179.46,6.46),(3.76,180.28,8.73),(5.84,178.45,8.68),(7.31,175.21,7.23),(9.72,174.1,5.72)],1.28)
bang([(2.14,175.32,8.5),(.87,177.4,9.59),(-.33,175.52,10.18),(.14,172.06,10.26),(.27,169.06,9.71),(.87,167.59,9.51)],1.03,.66)
bang([(2.3,178.24,8.47),(.57,179.13,9.42),(-1.68,176.32,10.12),(-1.46,171.91,10.44),(.46,168.79,10.34),(1.24,166.59,9.77)],1.16,.651)
bang([(2.19,176.11,8.6),(.89,177.66,9.76),(-.09,175.34,10.64),(.68,172.45,10.87),(2.14,171.28,10.22)],.77)
bang([(2,181.63,4.82),(.34,183.34,6.01),(-3.53,182.37,7.23),(-7.52,179.83,6.36),(-10.02,180.33,3.96)],1.22)
bang([(2,178.8,7.94),(-.39,180.17,9.12),(-2.7,177.31,10.44),(-3.53,172.92,10),(-2.17,170.36,9.55)],.19)
bang([(2.18,180.52,6.52),(2.46,183.51,4.62),(.77,185.12,2.45),(-2.57,185.43,1.6),(-6.23,183.22,.43)],.64)
for i in range(15):
    a=2*pi*i/15
    P=[]
    for t in np.linspace(0,1,6):
        ang=a+.32*t;h=.18+t*1.11
        P.append((11*sin(ang)*sin(h),173.87+11.62*cos(h)+.53*sin(9*t+i),11*cos(ang)*sin(h)-1.36))
    hair(P,.078,dir=(sin(a),1,cos(a)),loose=True)
# Fine counter-curves and coloured streaks
for s in [-1,1]:
    for j in range(5):
        a=5.51+j*.28
        hair([(s*(a-1.9),178.8-j*.34,8.16-j*.65),(s*a,175.53-j*.6,8.37-j*.62),(s*(a+.5),171.66-j*.8,7.41-j*.53),(s*(a+1.29),168.58-j*.2,6.62-j*.45),(s*(a+2.4),168.13-j*.69,5.85-j*.41)],.22+j*.034,.72 if j%2 else 0,(s*.35,.1,1),side(s)+'Fringe',.42)
    for j in range(4):
        n=1.02+j*.26
        hair([(s*(n+2),180,7.85),(s*(n+4),179.41-j*.74,7.33),(s*(n+6.4),177.46-j*.86,7.19),(s*(n+8.1),176-j*.79,6.03),(s*(n+10.13),176.78-j*1.42,4.73)],.082+j*.054,0,(0,0,1))
    for j in range(4):
        a=j*.94
        hair([(s*(a+2),169,-8.2),(s*(a+1.9),165,-8.52),(s*(a+1.4),162,-7.59),(s*(a+1.95),159.44-j*.49,-6.53)],1.32,.72 if j%2 else 0,(s*.31,0,-1))
bang([(2.01,176.23,8.96),(2.56,178.31,9.63),(5.42,176.89,9.23),(6.49,173.76,8.28),(8.06,170.42,6.62),(10.82,169.0,5.72)],1.31,.81)
bang([(2.17,176.02,9.02),(.94,177.07,10.61),(-.18,175.93,11.24),(.11,173.81,11.62),(.48,171.33,11.42),(1.76,169.53,11.04)],.65,.78)
bang([(2.17,176.87,9.2),(-.97,178.01,10.12),(-3.79,174.54,9.53),(-4.84,170.8,8.53),(-4.94,168.87,7.62)],.43)
bang([(2.05,177.56,8.48),(.31,177.9,9.21),(-2.95,176.86,10.31),(-4.32,174.4,9.97),(-5.64,170.79,8.21)],.62)
bang([(2.1,176.15,9),(2.18,177.86,9.81),(1.94,180.72,10.03),(1.61,182.12,8.5),(.12,183.72,5.01)],.67)
bang([(2.23,182.07,7.81),(2.58,180.29,9.67),(2.18,178.49,10.03),(2.04,176.59,9.54)],.68)
bang([(1.93,176.0,9.71),(.28,176.42,10.22),(-.51,174.63,10.97),(-.23,172.27,11.02),(.63,170.13,10.68),(1.23,167.01,10.14)],.41,.71)
bang([(1.56,179.4,8.91),(-.04,179.49,10.29),(-1.96,177.21,10.66),(-2.36,173.11,10.74),(-1.24,169.7,10.72),(.04,167.93,10.5)],.207)
bang([(3.11,181.5,5.92),(-1.28,182.39,8.43),(-5.34,180.34,8.93),(-7.86,179.21,8.4),(-9.91,180.39,7.47)],.168)
for s in (-1,1):
    for j in range(3):
        pts=[(s*3.42,178.36+j*.42,8.33),(s*(4.63+j*.31),175.08+j*.1,9.49),(s*(5.74+j*.49),173.1-j*.3,10.63),(s*(7.82+j*.45),172.5-j*.7,9.28),(s*(9.47+j*.36),173.34-j*.9,7.56)]
        hair(pts,[.71,.53,.216][j],.69 if j==2 else 0,(.2*s,0,1),side(s)+'Fringe')
# Mechas soltas, com raízes próprias, escalonadas para não esconder o brinco.
for s in [-1,1]:
    t=side(s)+'Fringe'
    for j in range(3):
        h=.41*j+(s+1)*.29
        hair([(s*(6.21+j*.23),176,4.48),(s*(7.83+.22*j),172.63+h,4.21),(s*(7.51+.28*j),169.69+h,4.69),(s*(6.91+.46*j),167.05+h,4.81),(s*(7.38+.54*j),165.39+h,4.27)],[.54,.39,.208][j],.71 if j!=1 else 0,(s*.36,.14,1),t,.34)
    hair([(s*6.26,173.2,6.72),(s*6.63,169.54,6.14),(s*5.99,166.36,6.74),(s*4.88,164.71,7.31),(s*3.72,164.29,7.4)],.252,.38,(s*.22,.02,1),t,.33)
    hair([(s*7.63,172.1,3.09),(s*8.53,170.52,2.84),(s*9.28,168.15,2.63),(s*8.68,166.19,2.24)],.58,.71,(s*.54,.08,1),t,.35)
    hair([(s*7.73,172.41,1.69),(s*9.11,169.7,.28),(s*9.27,167.72,-.37),(s*8.9,164.53,-.86),(s*9.68,162.79,-1.09)],.41,.63,(s*.72,0,.7),t,.42)
    for j in range(4):
        d=.82*j+.45*(s+1)
        hair([(s*5.51,179.11-d,5.36),(s*8.76,176.2-d,5.64),(s*10.14,174.15-d,4.21),(s*11.76,173.34-d,3.14),(s*(12.26+.91*sin(d)),174.11-d*1.42,1.86)],.061+.027*j,0,(s*.45,.14,1),t,.45)
    for j in range(4):
        z=.35-j*1.39
        hair([(s*8.33,168.87,z),(s*8.05,166.58,z-1.08),(s*6.92,163.13,z-.72),(s*6.6,160.4+.79*j,z-.52),(s*(7.31+.45*j),159.25+.81*j,z-.09)],.127+.089*j,.48 if j%2==0 else 0,(s*.65,0,.77),t,.47)
group='Marca';joint='head'
for s in (-1,1):
    tattoo([(5.53,173.11),(4.69,171.81),(3.12,170.73)],.067,ink,s,True)
    tattoo([(4.91,171.99),(5.09,171.35),(5.61,170.59)],.05,ink,s,True)
# A extremidade recolhida fica dentro do frontal. O anel é extrudado sobre o mesmo eixo.
group='Chifres';joint='head'
for s in [-1,1]:
    path=CubicSpline([0,.125,.275,.447,.614,.824,1],[(s*4.52,172.39,6.02),(s*5.26,173.19,7.84),(s*6.51,174.67,9.58),(s*8.17,177.11,10.36),(s*8.59,180.15,10.52),(s*6.41,183.74,9.36),(s*3.34,185.64,8.02)],bc_type='natural')
    def horn(x,y,z):return (s*4.86+.001*x,172.94+.001*y,7.166+.001*z)
    def radi(t):return 2.086*(1-t**1.89)**1.45*(1+.055*cos(38*t)+.023*sin(71*t))*(.73+.27*ease(t/.21))+.002
    def hornpoint(t,a,extra):
        v=path(t);D=unit(path(t,1));X=unit(np.cross(D,[0,0,1]));Y=np.cross(D,X)
        flute=.027*cos(9*a+3*t)+.037*sin(5*a+8*t)
        return v+(radi(t)*(1+flute)+extra)*(cos(a)*X+sin(a)*Y)
    for stripe in [False,True]:
        P=[];C=[]
        for t in (np.linspace(0,1,53) if not stripe else np.linspace(.281,.344,11)):
            R=[];Q=[]
            h=(t-.281)/.063
            for a in np.arange(28)*pi/14:
                R.append(hornpoint(t,a,.024+.117*max(0,sin(h*pi))**.37 if stripe else .0))
                k=a*s
                v=fade('070610','554051',.29+.211*sin(7*k+4*t)+.14*cos(t*43)+.131*cos(k)+.11*sin(a*11+19*t))
                v=fade(v,'b2122e',.91*bell((sin(a)+.05)/.135)*t)
                if stripe:
                    v=fade('342937','e4dce8',.355+.299*cos(a*4)+.218*sin(a*7)+.12*cos(3*t+20*a))
                    v=fade(v,'fff8ff',.81*bell((h-.20)/.083)+.53*bell((h-.78)/.08))
                    v=fade(v,'281c25',.86*(bell(h/.117)+bell((h-1)/.119)))
                Q.append(v)
            P.append(R);C.append(Q)
        rows(P,C,joint,{'Recolher':horn},closed=True,shade=.12)
    for j,branch in enumerate([[(.33,1.57),(.418,1.74),(.48,1.54),(.538,1.66),(.62,1.45),(.817,1.56),(.968,1.74)],[(.48,1.54),(.521,1.09),(.61,.82)],[(.48,1.54),(.435,1.98),(.418,2.38)]]):
        coords=CubicSpline(np.linspace(0,1,len(branch)),branch,bc_type='natural')(np.linspace(0,1,28 if not j else 13))
        def crack(off):return [hornpoint(t,pi+a,off) for t,a in coords]
        line(crack(.035),.111 if not j else .086,'60071a',m={'Recolher':horn},n=0)
        line(crack(.103),.051 if not j else .031,'f32132',m={'Recolher':horn},n=0)
        if not j:line(crack(.146),.018,'ffb8a4',m={'Recolher':horn},n=0)

# Corretivo da passagem intermediária entre as mechas.
for P,C,B,M,F in parts['Chifres']:
    h=np.clip((P[:,1]-173.56)/4.73,0,1)
    M['Impulso']=np.column_stack([np.sign(P[:,0])*.08*h,.21*h,1.92*h])

# Alfaiataria e forro
def torso(x,y,z):
    if y<112:return blend('hips','spine',ease((y-99)/13))
    if y<139:return blend('spine','chest',ease((y-112)/20))
    return blend('chest','upperChest',ease((y-139)/10))
joint=torso
group='Gola'
loft([(108,13,9),(113,12.88,8.58),(118,13.53,9),(127,14.1,9.46),(136,16.21,10.56),(143,17.49,10.94),(147,17.72,10.56),(149,16,9.6),(151,13.53,8.57),(153,9,6.8),(154,6,6),(154.1,.1,.1)],'191620',K=56,shade=.26)
def collar(x,y,z,a):
    return fade('120f19','342c3a',.48+.28*cos(42*a)+.095*cos(a*9)+.07*sin(y*8))
loft([(148,8.28,9.92),(150,7.45,8.81),(151.22,6.5,6.68),(151.78,6.05,6.4),(152.16,6.25,6.31),(152.38,6.16,6.29),(154.37,5.88,6),(155.01,5.7,5.87),(155.09,5.28,5.51),(154.93,4.61,4.55)],collar,lambda x,y,z:blend('upperChest','neck',ease((y-150)/6)),K=168,shade=.18,adjust=lambda x,y,z,a:(x,y+.91*(1-cos(a))-.53*ease((y-153)/2),z))
# Barra superior e costura da gola. O canelado acompanha a curva da malha.
for i in range(96):
    a=i*2*pi/96
    path=[(r*sin(a),y+.91*(1-cos(a))-.53*ease((y-153)/2),d*cos(a)) for y,r,d in [(151.65,6.25,6.61),(152.31,6.24,6.34),(154.37,5.88,6.0),(154.96,5.72,5.908),(155.091,5.61,5.74)]]
    sweep(path,.053,'100e18',lambda x,y,z:blend('upperChest','neck',ease((y-150)/6)),k=4,shade=.14)
sweep([(5.65*sin(a),154.55+.91*(1-cos(a)),5.8*cos(a)) for a in np.linspace(0,2*pi,98)],.074,'453449','neck',shade=.31)
for i in range(-9,10):
    x=i*.678
    sweep([(x,y,d*sqrt(1-(x/r)**2)) for y,r,d in [(112,13,8.69),(118,13.53,9),(127,14.1,9.46),(136,16.21,10.56),(143,17.49,10.94),(147,17.72,10.56),(149,16,9.6),(151,13.53,8.57)]],.038,'100e18',k=4)
coatprof=PchipInterpolator([28,45,71,91,105,115,123,132,144,149,152,155,156],[[26.4,20, .69],[24.3,18,.66],[21.8,15.3,.55],[19.7,14,.37],[17.45,12,.348],[15.29,10.58,.40],[16.07,11.01,.45],[17.56,11.81,.45],[19.38,12.17,.381],[22.72,11.52,.284],[17.5,9.45,.366],[6.95,7.28,.81],[6.25,6.88,1.24]])
def coat(s,y,u,pad=0):
    w,d,edge=coatprof(y);tail=sat((100-y)/72)
    a=edge+(pi-edge-.116*tail**2)*u
    r=.34*cos(19*u+sin(y*.053))*tail+.33*sin(11*u)*tail
    h=y+tail**5*(4.26*cos(7*u+1.7)-1.08)
    return (s*(w+pad+r)*sin(a),h,(d+pad+r)*cos(a)-.25+tail*2.7*sin(u*pi+2))
def tails(x,y,z):return blend('hips',side(1 if x>0 else -1)+'Tail',ease((107-y)/34)) if y<105 else torso(x,y,z)
def wind(x,y,z):return (x*(1+.38*sat((105-y)/82)**2),y+2.9*sat((91-y)/61)**2,z-9.8*sat((106-y)/76)**2)
for s in [-1,1]:
    for layer in [0,1]:
        group='Forro' if layer else 'Sobretudo'
        P=[];C=[]
        for y in np.linspace(28,156,57):
            R=[];Q=[]
            for u in np.linspace(0,1,45):
                x,h,z=coat(s,y,u,-.22*layer)
                R.append((x,h,z))
                val=.28+.13*sin(23*u+y*.024)+.16*cos(9*u-.4)+.085*cos(54*u+y*.049)+.16*ease((y-135)/15)
                val+=.37*bell((u-.012)/.021)+.22*bell((u-.62)/.048)
                Q.append(fade('090811','413d50',val) if not layer else fade('260817','872036',val*.81))
            P.append(R);C.append(Q)
        rows(P,C,tails,{'Eclipse':wind},shade=.16,flip=(s<0)!=bool(layer))
    group='Vies'
    for u in [.0,.29,.7,.996]:
        sweep([coat(s,y,u,.005) for y in np.linspace(28,155,43)],.083 if u==0 else .061,'a19cb1' if u==0 else '14111d',tails,{'Eclipse':wind},k=5)
    sweep([coat(s,28,u,.0) for u in np.linspace(0,1,48)],.087,'9995a9',tails,{'Eclipse':wind},k=6)
    group='Lapelas'
    def panel(L,R):
        P=[];C=[]
        for l,r in zip(L,R):
            row=[];cr=[]
            for t in np.linspace(0,1,9):
                x,y,z=mix(A(l),A(r),t)
                row.append((s*x,y,z+.30*sin(t*pi)+.59*ease((y-136)/7)))
                cr.append(fade('15121e','555062',.17+.29*t+.16*sin(t*7)+.1*cos(y*.34)))
            P.append(row);C.append(cr)
        rows(P,C,torso,flip=s>0,shade=.095)
        # A parte de baixo é costurada ao corpo do casaco, inclusive no ângulo de 3/4.
        if len(L)==4:
            for path_ in [A(P)[:,0],A(P)[:,-1],A(P)[-1]]:
                under=path_.copy()
                under[:,1]-=1.09
                under[:,2]-=2.28
                rows([path_,under],[[rgb('201b2c')]*len(path_),[rgb('0d0b15')]*len(path_)],torso,flip=s>0,shade=.12)
        for v in [A(P)[:,-1],A(P)[0],A(P)[-1]]:
            sweep(v,.132,lambda t,a:fade('6c6177','fffaff',.6+.26*sin(4*a+t*6)),shade=.23)
        sweep(A(P)[:,0],.106,ink)
    panel([(6.02,151.01,8.38),(6.24,148.56,10.69),(6.56,145,11.79),(6.81,141,11.91),(7.24,137.9,11.62),(7.43,133,10.76),(7.32,128.7,10.26),(7.01,125.1,10.14),(6.54,121.4,10.05)],
          [(14.8,148.4,8.52),(14.25,147.4,9.71),(13.62,145,10.13),(12.34,141,11.02),(11.52,137.9,10.46),(10.15,133,10.53),(8.82,128.7,10.44),(7.79,125.1,10.31),(6.66,121.4,10.06)])
    panel([(6.19,155.95,2.84),(5.83,154.81,5.5),(5.76,152.68,7.61),(6.11,150.87,9.52)],
          [(6.4,155.84,2.77),(8.78,154.16,4.64),(10.65,152.12,7.54),(13.34,149.62,8.97)])
    if s<0:
        sweep([(-8.41,149.48,10.91),(-8.61,148.56,11.63),(-8.88,146.89,12.21),(-9.03,145.46,12.54)],.092,'cac4d6',k=8,shade=.45)
    for j in range(2):
        if s<0:sweep([(-9.83,147.83-j*1.62,11.96+j*.49),(-8.73,148.19-j*1.62,11.94+j*.53),(-7.62,148.55-j*1.62,11.82+j*.63)],.173,silver,k=9,shade=.38)
    sweep([coat(s,149,u,.079) for u in np.linspace(.48,1,16)],.086,'757087',k=5)
    sweep([(s*12.7,106,6.44),(s*15.95,112,3.6)],.29,ink)
def eclipse(x,y,z,r,s):
    for d in [-1,1]:
        pts=[(x+d*r*cos(a),y+r*sin(a),z-.12*s*abs(cos(a))) for a in np.linspace(-1.34,1.34,28)]
        sweep(pts,lambda t:r*.14*(sin(pi*t)**.56+.01),silver,k=8,shade=.32)
    for sc,Z,c in [(1.24,z,'150e18'),(1,z+.097,'cf1029'),(.62,z+.137,'ff5961')]:
        loft([(y+r*sc*u,r*sc*w,.049,z+(Z-z)*s,x) for u,w in [(-1.22,.008),(-.25,.115),(0,.35),(.24,.115),(1.22,.008)]],c,K=8,shade=.18)
group='Insignia'
eclipse(10.14,146.22,12.36,1.54,1)
eclipse(0,142.13,-12.89,3.47,-1)
group='Correntes'
def chain(path,n,width,bind):
    points=CubicSpline(np.linspace(0,1,len(path)),path,bc_type='natural')
    for j,t in enumerate(np.linspace(0,1,n)):
        tangent=unit(points(t,1));x=unit(np.cross(tangent,[0,0,1]))
        e=x*(.46 if j%2 else .94)+np.cross(tangent,x)*(.85 if j%2 else .19)
        P=[points(t)+width*(cos(a)*tangent+.57*sin(a)*e) for a in np.linspace(0,2*pi,11)]
        sweep(P,.047 if width<.38 else .072,'c1bcca',bind,k=4,shade=.57)
for i in range(2):
    path=[]
    for x in np.linspace(-6.58,6.58,12):
        y=146.91-2.23*i+(4.35+.88*i)*(x/6.58)**2
        path.append((x,y,11.59-.054*x*x+.29*i))
    chain(path,51+i*4,.249,lambda x,y,z:blend('upperChest','Chain',ease(1-abs(x)/6.5)))
group='Cintura'
loft([(89,9,6),(91.1,14.6,8.9),(96,16.6,10.18),(104,15.1,9.82),(111,13.54,9.16),(113,13.33,9.31)],'1f1c28',torso,shade=.22)
loft([(109.34,13.91,9.73),(109.6,14,10),(113.43,13.72,9.86),(113.74,13.55,9.71)],'110f19',torso,shade=.24)
for p,q in [((-2.96,109.33,10.08),(-2.89,113.62,10.08)),((2.96,109.33,10.08),(2.89,113.62,10.08)),((-3,113.63,10.09),(3,113.63,10.09)),((-3,109.29,10.09),(3,109.29,10.09)),((-2.91,111.54,10.09),(.18,111.54,10.08))]:
    sweep([p,q],.24,silver,k=8,shade=.46)
chain([(3.9,109.33,10.54),(5.52,104,11.57),(9.25,99.76,11.91),(13,99.7,9.68)],25,.4,torso)
chain([(3.9,109.33,10.54),(6.1,106,11.74),(9,104,11.37),(12,104.55,9.76)],20,.39,torso)

# Membros e articulações. Construção em repouso, exportação em T.
for s in [-1,1]:
    pref=side(s)
    group='Braco_'+pref
    up,lo,hand=[pref+i for i in ['UpperArm','LowerArm','Hand']]
    def bindArm(x,y,z):
        if y>=112:return blend(lo,up,ease((y-112)/8))
        return blend(hand,lo,ease((y-87)/4))
    joint=bindArm
    def sleeve(x,y,z,a):
        k=.4+.155*cos(a*3+.6)+.09*sin(a*7+y*.04)+.07*cos(2*y+a)
        k+=.21*bell((y-149.9)/1.6)
        return fade('0c0b12','373241',k)
    def wrinkle(x,y,z,a):
        y+=ease((y-145)/6)*(.05-sin(a)*s*.64*ease((152-y)/1.35))
        x-=s*ease((y-144)/7)*.72
        v=.52*sin(y*1.8+cos(a)*3)*bell((y-116.4)/6)+.16*sin(y*2+sin(a)*2)*bell((y-95)/5)
        return x+sin(a)*v,y,z+cos(a)*v
    loft([(y,r,r*1.15,0,s*19.6) for y,r in [(89,4.49),(93,4.56),(95,4.38),(99,4.55),(103,4.8),(109,5.08),(112,5),(113.5,5.11),(115,4.73),(116.5,5.28),(118.3,4.93),(120,5.35),(122,5.26),(124,5.59),(127,5.34),(132,5.36),(139,5.57),(144.5,5.67),(148,5.48),(149.26,5.03),(150.34,4.13),(151.14,2.46),(151.41,.03)]],sleeve,adjust=wrinkle,shade=.31,K=28)
    for y0,y1,w,c in [(88.26,93.78,4.74,'201c27'),(88.36,88.82,4.79,silver),(92.84,93.19,4.79,silver),(93.52,93.94,4.72,'080810')]:
        loft([(y0,3.31,4,0,19.6*s),(y0,w,w*1.18,0,19.6*s),(y1,w,w*1.18,0,19.6*s),(y1,w-.6,(w-.6)*1.18,0,19.6*s)],c,K=28,shade=.32)
    for i in range(2):ellipse(s*22.62,90.1+i*1.45,4.42,.37,.38,.35,'aaa2b3',K=8,N=6,shade=.5)
    for y in (90.14,91.06):
        loft([(y-.14,4.81,5.72,0,s*19.6),(y+.13,4.81,5.72,0,s*19.6)],'867f91',lo,K=32,shade=.31)
    joint=hand
    # Palma, relevo dos metacarpos e dedos contínuos com três falanges cada.
    group='Braco_Mao_'+pref
    def derm(x,y,z,a):
        return fade('ba8387','f5dce0',.59+.16*sin(a*s)+.17*cos(a*4+y*.22)+.055*sin(y*2))
    loft([(y,rx,rz,z,19.6*s) for y,rx,rz,z in [(79.24,.17,2.71,-.07),(79.46,1.17,3.36,.02),(80.17,1.46,3.72,.06),(81.26,1.61,3.89,.09),(82.7,1.74,3.77,.09),(84.42,1.62,3.39,.04),(86.36,1.41,2.76,0),(87.1,1.48,2.78,0),(89,1.95,2.98,.12),(91,2.07,3.24,.12)]],derm,K=28,shade=.093,powr=.88)
    for i,(name,baseY,Z,L) in enumerate([('Index',80.34,2.78,7.28),('Middle',80.25,.912,8.24),('Ring',80.32,-.946,7.89),('Little',80.72,-2.68,6.55),('Thumb',84.45,2.13,6.6)]):
        par=hand;js=[]
        def fp(t):
            if i==4:return ((18.83-1.87*t-.41*sin(pi*t))*s,baseY-L*t,Z+2.19*sin(t*1.71)+.98*t)
            inward=(2.12,2.95,3.31,3.26)[i]
            return ((19.82+.44*sin(t*pi)-inward*(.11*t+.89*ease((t-.21)/1.19)))*s,baseY-t*L+.53*t**3,Z*(1+.128*t)+(.33 if i==0 else .02)*t)
        for f,k in zip((0,.445,.737),['Metacarpal','Proximal','Distal'] if i==4 else ['Proximal','Intermediate','Distal']):
            n=pref+name+k;bone(n,fp(f),par);par=n;js.append(n)
        def jb(t):
            return blend(js[0],js[1],ease((t-.363)/.169)) if t<.6 else blend(js[1],js[2],ease((t-.65)/.166))
        PP=[];CC=[];BB=[]
        r0=[.85,.889,.83,.72,1.01][i]
        for t in [-.13,0,.08,.16,.26,.384,.441,.48,.58,.69,.739,.79,.869,.918,.959,1.0,1.03,1.045,1.05]:
            r=r0*(1.06-.31*t+.072*bell((t-.43)/.064)+.04*bell((t-.746)/.048))
            if t>.96:r*=sqrt(max(.0002,1-((t-.96)/.09)**2))
            if i==4:r+=.64*ease((.59-t)/.6)
            v=A(fp(t));tangent=unit(A(fp(t+.01))-A(fp(t-.01)))
            X=unit(np.cross(tangent,[0,0,1]));Y=unit(np.cross(tangent,X))
            rr=[];qs=[]
            for ang in np.arange(12)*pi/6:
                rr.append(v+r*(1.02*X*cos(ang)+.958*Y*sin(ang)))
                qs.append(fade('ab757d','f5dcdb',.69-.26*bell((t-.46)/.024)-.19*bell((t-.74)/.022)-.22*cos(ang)*s-.21*t**3))
                BB.append(jb(t))
            PP.append(rr);CC.append(qs)
        rows(PP,CC,BB,closed=True,shade=.1)
        # Convex nail bed with a narrow cool specular stripe
        pp=[];cc=[]
        for t in np.linspace(.825 if i!=4 else .813,1.026,10):
            v=A(fp(t));tan=unit(A(fp(t+.01))-A(fp(t-.01)))
            X=unit(np.cross(tan,[0,0,1]));Y=unit(np.cross(tan,X))
            width=.604*r0*max(.001,sin(pi*sat((t-.84)/.2)))**.34
            rad=r0*(1.05-.31*t)
            if t>.96:rad*=sqrt(max(.02,1-((t-.96)/.104)**2))
            rr=[];cr=[]
            for u in np.linspace(-1,1,9):
                ang=(.27 if i!=4 else 1.64)+u*.67
                rr.append(v+X*(-s*cos(ang))*rad*1.17+Y*sin(ang)*rad*min(1.12,.44+width*1.32))
                cr.append(fade('15101a','ac9db0',.64*bell((u-.43)/.19)+.26*bell((t-1.0)/.013)))
            pp.append(rr);cc.append(cr)
        rows(pp,cc,js[-1])
        if i<4:
            a,b,c=fp(.035);ell=a+s*(.87 if i in [1,2] else .67)
            line([(s*20.88,86.41,c*.57),(s*(21.38-.17*abs(c)),82.71,c*.89),(ell,b-.41,c)],.062,'ecced0',hand,k=5,n=8)
        if i==1 or (i==3 and s<0):
            for a,d,r,colr in [(.171,.272,1.02,silver),(.178,.195,1.04,ink),(.237,.252,1.04,ink)]:
                sweep([fp(a),fp(d)],r*r0*1.09,colr,js[0],k=14,shade=.4)

    for n in [up,lo,hand]+[name for name in bones if name.startswith(pref) and name.endswith(('Proximal','Distal','Intermediate','Metacarpal'))]:arms[n]=s
    group='Calca'
    def leg(x,y,z):return blend(pref+'LowerLeg',pref+'UpperLeg',ease((y-49)/11)) if y<85 else blend(pref+'UpperLeg','hips',ease((y-85)/13))
    joint=leg
    def fabric(x,y,z,a):
        d=sin(y*1.35+2.7*sin(a))*.48*(bell((y-51)/6.3)+bell((y-29)/4.41))
        return (x+d*sin(a),y,z+d*cos(a))
    loft([(y,r,r*1.25,.53,s*(10.91-(y-18)*.031)) for y,r in [(17,4.45),(23,5.18),(26,5.53),(27.5,5.83),(29,5.3),(31,5.98),(34,5.7),(42,6.06),(47,5.8),(49,6.04),(50.6,5.77),(52,6.09),(54,6.24),(57,6.36),(65,7.07),(74,7.88),(88,8.68),(95,8.27),(100,7.52),(103,6.53),(105,2.31)]],lambda x,y,z,a:fade('100f17','322e38',.39+.16*cos(a*4)+.19*cos(a*7+y*.024)+.062*sin(y*.91+a)),adjust=fabric,shade=.19,K=32)
    group='Botas'
    joint=pref+'Foot';x=s*10.79
    def leather(xx,y,z,a):
        d=.39+.18*cos(a*3.2)+.095*cos(a*12+y*.16)+.095*sin(y*1.43+a)
        d+=.42*bell((a-.68)/.186)+.26*bell((a-5.32)/.29)+.39*bell((y-6.29)/.57)
        return fade('090811','4b4453',d)
    def shoe(xx,y,z,a):
        f=1+.058*cos(a)-.12*bell((z-4.12)/2.66)
        return x+(xx-x)*f,y,z
    # Rolled sole edge, heel, toe and ankle are four different volumes.
    for low,high,c,w in [(.27,1.81,'0c0a13',5.11),(1.78,2.19,'4a4556',5.17),(2.15,2.66,'16131b',5.07)]:
        loft([(y,r,12.24*(r/w),5.54,x) for y,r in [(low,.04),(low,w-.15),(low+.09,w),(high,w),(high+.04,w-.18),(high+.08,.06)]],c,powr=.78,adjust=shoe,shade=.34,K=36)
    loft([(h,w,d,-2.44,x) for h,w,d in [(0,4.29,4.1),(.2,4.42,4.22),(1.52,4.45,4.17)]],'15111b',powr=.481,shade=.31,K=16)
    loft([(y,w,d,h,x) for y,w,d,h in [(2.39,4.97,12.07,5.38),(3.46,5.02,12.04,5.41),(4.63,4.91,11.68,5.17),(5.36,4.79,11.24,4.78),(6.29,4.64,10.23,4.03),(6.8,4.42,9.24,3.42),(7.66,4.29,7.71,2.33),(8.95,4.13,6.58,1.47),(10.31,4.01,5.81,.78),(11.07,3.99,5.74,.51),(12.38,3.89,5.63,.21),(14.5,3.95,5.71,.03),(18,4.18,5.96,.06),(21,4.23,5.99,0),(22.7,4.38,6.08,0),(23.45,4.43,6.07,0),(23.64,3.57,5.71,0)]],leather,powr=.82,adjust=shoe,shade=.29,K=38)
    for a in [-1,1]:
        sweep([(x+a*w,y,z) for w,y,z in [(3.91,3.5,8.82),(3.27,6.5,7.84),(2.51,9.4,6.57),(2.04,13.82,5.24),(2.23,22.63,5.47)]],.11,'5c5765',n=13,k=6)
        line([(x+a*4.19,4.02,-3),(x+a*3.91,9.32,-2.13),(x+a*4.1,21.97,-1.8)],.092,'564e5d')
    sweep([(x+4.13*sin(a),3.11+3.06*cos(a),11.02-.82*cos(a)) for a in np.linspace(-1.47,1.47,25)],.079,'625966',k=5)
    for i in range(9):
        y=7.87+i*1.81;z=5.46+4.28*exp(-.7*i)+.16*max(i-5,0)
        for a in (1,-1):
            ellipse(x+a*1.82,y,z,.25,.29,.19,'9d95a3',N=6,K=8)
            if i<8:sweep([(x+a*1.87,y,z+.07),(x,y+.88,z+.32-1.12*exp(-.7*i)),(x-a*1.87,y+1.82,z+.07-2.14*exp(-.7*i))],.155,'4f4756',k=6,shade=.4)
    for y in [19.37]:
        loft([(y+d,4.49,6.23,.04,x) for d in [0,2.01]],'211d27',powr=.76,shade=.39,K=28)
        for dx,dy,w,h in [(-1.27,0,.195,2.24),(1.27,0,.195,2.24),(0,1.06,2.7,.19),(0,-1.06,2.7,.19)]:
            cub((x+s*2.71+dx,y+.99+dy,5.82),[w,h,.24],silver)
# Ajustes de silhueta em coordenadas do corpo.
def reshape(p,k):
    p=p.copy();x,y,z=p.T
    if k=='Botas':
        x[:]=np.sign(x)*10.79+.926*(x-np.sign(x)*10.79)
        y[:]+=np.clip((z-12.4)/5.04,0,1)**2*.53
    if k=='Calca':
        f=np.interp(y,[17,22,23.75,24.76,27.5,32,45,53,71,91],[.762,.7,.732,.795,.807,.833,.825,.815,.837,1])
        x[:]=np.sign(x)*((10.79-(y-18)*.026)*(1-f))+x*f
        z[:]*=f+.012
    if k in ['Sobretudo','Vies','Forro','Gola','Lapelas','Insignia','Correntes','Cintura']:
        a=np.interp(y,[89,107,115,126,139,148,152,156],[1,.971,.926,.979,1.026,1.016,1,1])
        x[:]*=a
        z[:]+=np.sign(z)*np.exp(-((y-139)/7.45)**2)*(.76+.33*np.exp(-((np.abs(x)-7)/3.2)**2))
    if k in ['Rosto','Cabelo','Pele','Chifres','Cruzes','Labios','Presas','Marca'] or k.startswith(('Esclera','Tracos','Iris','Olho','Sobrancelha')):
        z[:]+=np.minimum(z,0)*.078*np.clip((y-156)/10,0,1)
        if k=='Cabelo':
            # Afina as mechas na altura da orelha e libera os brincos.
            mask=np.exp(-((abs(x)-8.61)/2.23)**2-((y-165.34)/3.48)**2-((z-1.94)/3.51)**2)
            z[:]-=mask*1.54
            y[:]+=mask*.79
            x[:]+=np.sign(x)*np.clip((y-176)/6,0,1)*.32
            y[:]+=np.clip((-z-2)/6,0,1)*np.clip((168-y)/5,0,1)*1.69
            z[:]-=np.clip((z-9.58)/2.7,0,1)*.49
            # Pontas soltas e reflexos mais frios nas camadas inferiores.
            x[:]+=np.sign(x)*.46*np.clip((abs(x)-8.8)/2.5,0,1)*np.clip((y-173)/5,0,1)
            z[:]-=.24*np.clip((-z-8.)/3,0,1)
        if k=='Cruzes':
            z[:]+=(abs(x)-6.75)*.55
        y[:]-=np.maximum(0,y-171)*.036
    return p
# Abre uma passagem em torno da raiz durante o crescimento. As mechas da testa
# seguem para o centro e as das têmporas sobem ou caem conforme a posição.
for P,C,B,M,F in parts['Cabelo']:
    if 'Eclipse' not in M:continue
    target=P+M['Eclipse']
    x,y,z=target.T
    along=np.clip((z-7.67)/2.3,0,1)
    dx=abs(x)-(5.41+1.73*along)
    dy=y-(173.28+2.12*along)
    r=np.hypot(dx,dy*1.03)
    r0=np.maximum(.12,r)
    amount=np.clip((z-5.59)/2.25,0,1)*np.logaddexp(0.,(2.58-r)*4.3)/4.3
    from scipy.ndimage import gaussian_filter1d
    # Filtra o deslocamento ao longo da mecha para não recortar a sua silhueta.
    k={72:6,78:3,136:8,180:10,416:16}.get(len(P),3)
    def spread(delta):
        span=delta.reshape(-1,k)
        return (.6*gaussian_filter1d(span,.82,axis=0)+.4*gaussian_filter1d(span.mean(axis=1,keepdims=True),1.12,axis=0)).ravel()
    x+=spread(np.sign(x)*amount*dx/r0)
    y+=spread(amount*dy/r0)
    z-=spread(amount)*.87
    M['Eclipse']=target-P

for k,chunks in parts.items():
    for item in chunks:
        old=item[0];item[0]=reshape(old,k)
        if k=='Cabelo':
            lower=np.clip((175.5-old[:,1:2])/10,0,1)*np.clip((1-old[:,2:3])/7,0,1)
            item[1]=item[1]*np.array([.98,.976,.998])*(1-.294*lower)
        item[3]={n:reshape(old+v,k)-item[0] for n,v in item[3].items()}
for n in list(bones):
    if n in ('Bang','Chain') or n.endswith(('Fringe','Drop','Tail')) or n.startswith('Lock'):
        length=33 if n.endswith('Tail') else 4 if n=='Chain' or n.endswith('Drop') else 7
        bone(n+'Tip',bones[n][0]+[0,-length,0],n)
from exportar import build
build(bones,parts,arms,atlas)
