"""Textura facial em coordenadas cilíndricas do crânio. Iluminação de anime pintada por planos."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from materiais import png
def pintura(perfil):
    # A costura fica na nuca. No eixo vertical, 0 corresponde à base do queixo.
    q=np.linspace(-np.pi,np.pi,1536,dtype='f4')[None,:]
    y=np.linspace(158.5,181.75,1024,dtype='f4')[:,None]
    w=perfil(np.clip(y[:,0],158.55,181.69))[:,0,None].astype('f4')
    x=w*np.sin(q); a=abs(x); ang=abs(q); front=(ang<1.68)
    def g(t):return np.exp(-t*t)
    def s(t):
        t=t.clip(0,1)
        return t*t*(3-2*t)
    def e(cx,cy,rx,ry):return g((x-cx)/rx)*g((y-cy)/ry)
    rgb=np.zeros(x.shape+(3,),'f4')
    rgb[:]=[223,199,203]
    def wash(color,alpha,mask=True):
        c=np.array(list(bytes.fromhex(color)),dtype='f4')
        if mask:alpha=alpha*front
        rgb[:]+=(c-rgb)*np.clip(alpha,0,1)[...,None]
    # Planos laterais, sombras sobre a têmpora e luz refletida na bochecha.
    wash('b8919b',.84*s((ang-.64)/1.09),False)
    wash('805567',.55*s((ang-1.0)/.88)*s((165.5-y)/4.3),False)
    wash('583745',.61*s((ang-1.26)/.38)*s((165.32-y)/2.14),False)
    wash('5e394b',.95*s((158.63+.067*a-y)/.104),False)
    wash('fcdfdc',.38*g((a-2.91)/3.4)*g((y-165)/2.14))
    wash('ffe9e6',.26*e(.26,159.97,2.42,1.31))
    wash('d37779',.19*g((a-4.24)/1.98)*g((y-167.1)/.89))
    wash('eca0a4',.13*g((a-3.91)/1.84)*g((y-166.31)/1.23))
    wash('593947',.55*s((y-170.34+.43*np.sin(x*1.5))/3.66),False)
    wash('865261',.47*s((a-4.74)/1.96)*s((y-163.54)/3.16))
    wash('764e61',.38*s((y-166.48)/4.16)*g((x+.69)/1.56))
    for cx,cy,dx,r in [(-4.91,168.54,.27,.34),(5.73,169.08,-.35,.25),(-.84,169.32,-.44,.87),(.74,166.78,-.53,.45),(3.56,169.8,.36,.28)]:
        wash('653e50',.32*g((x-cx-(y-cy)*dx)/(r+.09*abs(y-cy)))*s((y-cy+.47)/2.3))
    # Órbitas e dobras das pálpebras.
    u=(a-1.71)/4.32
    wing=s((u+.14)/.55)*s((1.16-u)/.33)
    curve=np.maximum(0,np.sin(np.pi*np.clip(u,0,1)))**.78
    y0=168.54+.73*u
    top=y0+.375*curve
    bot=y0-.685*curve
    wash('774755',.55*g((a-3.73)/2.72)*g((y-169.45)/1.31))
    wash('794452',.48*wing*g((y-top-.09)/.76))
    wash('421b2e',.52*wing*g((y-top-.03)/.29))
    wash('f7cac5',.38*wing*g((y-top-.295)/.116))
    wash('682635',.39*wing*g((y-bot)/.31))
    wash('7d3944',.23*wing*g((y-bot+.09)/.54))
    wash('ffddd9',.52*wing*g((y-bot+.13)/.054))
    wash('753843',.39*s((u-.52)/.5)*s((1.23-u)/.24)*g((y-168.96-.73*(u-1))/.79))
    # Nariz: gume, meia-luz, sombra em cunha, asas e base da ponta.
    wash('94626e',.16*e(-.28,166.53,1.29,2.2))
    edge=np.interp(y,[163.8,164.24,164.96,165.46,167.11,169.1,170.9],[0,-.63,-1.50,-1.65,-1.0,-.84,-.22])
    border=np.interp(y,[163.8,164.55,165.29,166.56,168.3,170],[.17,-.12,-.31,-.25,-.11,.04])
    shadow=s((x-edge+.03)/.15)*s((border-x+.17)/(.41+.25*g((y-165.69)/1.06)))*s((y-163.85)/.28)*s((169.73-y)/1.94)
    wash('825465',shadow*(.23+.16*g((y-165.48)/1.2)))
    wash('9d6570',.4*e(-.36,164.63,.89,.59)+.24*e(.64,164.55,.6,.31))
    wash('895465',.33*g((y-163.99-.59*a)/.092)*g(a/.81))
    wash('75424b',.36*e(.07,164.33,.26,.23))
    wash('fff2ed',.54*e(.14,165.34,.185,.55)+.30*e(.24,166.16,.1,.74))
    wash('fff3e9',.47*e(.08,165.19,.1,.162))
    wash('ffe4dd',.45*e(.78,164.81,.28,.145))
    wash('a46e7b',.13*e(0,163.45,.39,.49))
    # Sombra dos lábios, animados em outra malha.
    wash('9a5663',.19*e(0,162.61,2.19,.71))
    wash('864751',.34*e(0,161.48,1.09,.26))
    wash('76414e',.17*g((y-161.31-.14*x*x)/.14)*g(x/1.18))
    wash('713646',.24*g((a-1.97)/.33)*g((y-162.59)/.26))
    wash('fff3ee',.38*e(.09,160.83,.68,.21))
    rgb+=np.random.default_rng(717).normal(0,.23,x.shape)[...,None]
    return png(rgb)
