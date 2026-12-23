"""Phi Long Tai Thien (357), v2, the size of the original: gold fire dragon. Original model, no pixels from the game."""
from stage import *
L=param('length',172.0); HZ=53.0; X0=0.0
# spine and body radius
def spine(u,ph):
    u=np.asarray(u,float); g=np.clip(u/0.28,0,1); g=g*g*(3-2*g)
    a=TAU*2.05*u-ph
    x=X0-L*u
    y=(1.2+11*g)*np.cos(a+.5)*(1-.25*u)
    z=HZ+(1.0+10.5*g)*np.sin(a)*(1-.35*u)+3*np.sin(math.pi*u)
    return np.stack([x,y,z],-1)
def frame(u,ph):
    e=1e-3; P=spine(u,ph); T=spine(np.asarray(u)-e,ph)-spine(np.asarray(u)+e,ph)
    T/=np.linalg.norm(T,axis=-1,keepdims=True)
    N=np.array([0,0,1.])-T*T[...,2:3]; N/=np.linalg.norm(N,axis=-1,keepdims=True)
    return P,T,N,np.cross(N,T)                 # B = left side
RU=[0,.05,.12,.22,.34,.5,.66,.8,.92,1.0]; RR=[7.6,7.2,8.2,9.8,9.4,8.4,6.7,4.6,2.6,.7]
def rad(u): return np.interp(u,RU,RR)
def surf(u,th,k,ph):                          # th=0 is the back, +-pi the belly
    P,T,N,B=frame(u,ph); r=(rad(u)*k)[...,None]
    return P+r*(np.cos(th)[...,None]*N*1.05+np.sin(th)[...,None]*B)

material('gold',.40,.30,.12); material('lava',0,.8,1.25); material('belly',.1,.45,.28)
material('horn',.05,.35,.30); material('fire',0,.7,.62); material('eye',0,.2,3.0)
GOLD=np.array([1,.50,.085]); PALE=np.array([1,.74,.30]); DEEP=np.array([.80,.16,.012]); IVORY=np.array([1,.86,.55])


# dragon
fr=np.random.default_rng(9); TJ=fr.random((400,4))
def build(f):
    ph=TAU*f/NF
    # core: hot skin that shines through the gaps between the scales
    n,m=200,28; u=np.linspace(0,1,n); a=np.linspace(0,TAU,m,endpoint=False); U,A=np.meshgrid(u,a,indexing='ij')
    mesh('core',surf(U,A,np.full(U.shape,.95),ph),grid_faces(n,m),'lava',np.broadcast_to(DEEP,(n*m,3)))
    # scales: overlapped pointed plates with a raised keel
    S=Batch(); la=np.array([-.52,.52,-.56,.56,-.30,.30,0,0,0]); lb=np.array([0,0,.5,.5,.95,.95,1.28,.1,.62]); lk=np.array([1.0,1.0,1.06,1.06,1.13,1.13,1.19,1.08,1.19])
    FA=[(0,7,8,2),(7,1,3,8),(2,8,4),(8,3,5),(4,8,6),(8,5,6)]
    uu=.012; i=0; Us=[];As=[];Ks=[];Cs=[]
    while uu<.985:
        r=float(rad(uu)); st=(.36*r+.62)/L; cnt=11; span=math.radians(268); dth=span/cnt
        for j in range(cnt+(i%2)):
            th=-span/2+(j+(0 if i%2 else .5))*dth
            Us.append(uu+lb*st*1.25); As.append(th+la*dth*1.02); Ks.append(lk)
            back=math.cos(th/1.5); sh=.86+.14*math.sin(i*7.1+j*3.7)
            c=(GOLD*(1-.35*max(0,back)**3)+PALE*.35*max(0,back)**3)*sh
            Cs.append(np.stack([c*k for k in (.55,.55,.85,.85,1.05,1.05,1.2,.8,1.15)]))
        uu+=st; i+=1
    Us=np.clip(np.array(Us),0,1); V=surf(Us,np.array(As),np.array(Ks),ph)
    F=[tuple(k*9+q for q in f_) for k in range(len(Us)) for f_ in FA]
    mesh('scales',V,F,'gold',np.clip(np.array(Cs),0,1),False)
    # belly plates
    Bp=Batch(); uu=.01
    while uu<.95:
        st=(.34*float(rad(uu))+.6)/L; th=math.pi+np.linspace(-.78,.78,9)
        for_u=np.array([0,.55,1.12])*st+uu; k=np.array([.99,1.06,1.10])
        UU=np.repeat(for_u[:,None],9,1); TH=np.repeat(th[None],3,0); KK=np.repeat(k[:,None],9,1)
        Bp.add(surf(np.clip(UU,0,1),TH,KK,ph),grid_faces(3,9,False),IVORY*.92); uu+=st
    Bp.out('belly','belly')
    Fi=Batch(); G=Batch(); Hn=Batch(); E=Batch(); La=Batch()
    YEL=[1,.80,.26]; ORG=[1,.34,.03]; RED=[.85,.10,.0]
    # dorsal flame crest
    for k,uu in enumerate(np.arange(.03,.97,.0185)):
        P,T,N,B=frame(uu,ph); r=float(rad(uu)); w=math.sin(ph*1+k*2.4)*.8; h=(r*.95+2.6)*(1.0+.25*math.sin(k*1.9)); 
        tube(Fi,bez([P+N*r*.9,P+N*(r+h*.7)-T*h*.35,P+N*(r+h*.95)-T*(h*1.25)+B*w],8),np.linspace(1,.03,8)*(r*.20+.55),YEL,ORG,6,.5)
    # tail tuft
    for k in range(11):
        P,T,N,B=frame(.955,ph); a=TAU*k/11; o=np.cos(a)*N+np.sin(a)*B; w=math.sin(ph+k)*2
        tube(Fi,bez([P,P-T*8+o*5,P-T*(19+5*TJ[k,0])+o*(2.5+w)],9),np.array([.8,1.5,1.6,1.4,1.2,.9,.6,.3,.05]),YEL,RED,6)
    # legs with four claws each
    for uu,sg,reach in ((.20,1,1),(.215,-1,.7),(.56,1,-.25),(.575,-1,-.5)):
        P,T,N,B=frame(uu,ph); r=float(rad(uu)); q=sg*B; sw=math.sin(ph+uu*9+sg)*1.4; s=.9 if uu<.4 else .82
        hip=P+q*r*.65-N*r*.35; kn=hip+(q*6.5-N*(5+sw*.4)-T*3.5)*s; an=kn+(q*2.0-N*5.0+T*(8.5*reach+sw))*s
        tube(G,bez([hip,hip+q*4*s,kn],8),np.linspace(4.2,2.7,8)*s,GOLD*.95,GOLD*.8,10)
        tube(G,bez([kn,kn-N*2*s,an],8),np.linspace(2.7,1.7,8)*s,GOLD*.85,PALE,10)
        for z in range(3): tube(Fi,bez([kn-T*z,kn-T*(4+z*2)+N*2,kn-T*(9+z*2)+N*(4-z*2)],6),np.linspace(1.1,.05,6),YEL,ORG,5)
        fw=T*(1 if reach>0 else .75)-N*.35
        for c in (-1.5,-.5,.5,1.5):
            d=fw+q*c*.42; k1=an+d*3.0*s+N*.8; k2=an+d*6.2*s-N*2.6
            tube(G,bez([an,an+d*1.5*s+N*1.2,k1],6),np.linspace(1.35,1.05,6)*s,PALE,PALE,8)
            tube(Hn,bez([k1,k1+d*2.0*s,k2],6),np.linspace(.95,.05,6)*s,IVORY,[1,.95,.8],6)
    # head
    P,T,N,B=frame(0.0,ph); hs=1.02; nod=math.sin(ph)*.05; T2=T*math.cos(nod)+N*math.sin(nod); N2=N*math.cos(nod)-T*math.sin(nod)
    H=lambda V:(lambda V:P+hs*(V[...,0:1]*T2+V[...,1:2]*B+V[...,2:3]*N2))(np.asarray(V,float))
    h=lambda *p:H(np.array(p,float))
    loft(G,[(-9,0,6.6,6.8),(-4,1.2,8.2,7.6),(1,2.6,8.9,7.8),(5,3.2,8.4,7),(9,3.0,6.9,5.4),(13,2.4,5.6,4.2),(18,2.1,5.2,3.7),(22,2.3,5.7,4.1),(25.5,2.0,5.2,3.6),(27.6,1.3,3.4,2.2)],H,GOLD*.55+PALE*.45)
    j=1+.12*math.sin(ph); jaw=lambda x:-4.2-(x*.36)*j
    loft(G,[(-3,-4.0,6.6,2.6),(3,jaw(3)-.6,6.0,2.5),(9,jaw(9),4.8,1.9),(15,jaw(15),4.2,1.6),(20,jaw(20)+.4,3.8,1.6),(23,jaw(23)+1.0,2.2,1.1)],H,GOLD*.85)
    loft(La,[(-1,-2.6,5.2,2.6),(6,-2.8,4.4,2.4),(12,-3.6,3.0,1.6)],H,[1,.22,.02])
    tube(Fi,H(bez([(4,0,-4.5),(14,0,-6.6),(22,0,-4.2),(27,1.5*math.sin(ph),-6.4)],10)),np.array([1.9,2,2,1.8,1.6,1.4,1.1,.8,.5,.1]),[1,.3,.05],[1,.62,.15],8,1.4)
    for sg in (1,-1):
        for x,w,l in ((25.6,2.6,3.6),(23,4.5,4.2),(19.5,4.4,2.4),(16.5,4.4,2.2),(13.5,4.7,2.0),(10.5,5.2,1.8)):
            tube(Hn,H(bez([(x,sg*w,-.6),(x+.2,sg*w,-.6-l*.5),(x-.5,sg*w*.95,-.6-l)],5)),np.linspace(.85,.05,5),[1,.95,.82],None,6)
        for x,w,l in ((21.5,2.8,3.4),(18,3.5,2.0),(15,3.8,1.8),(12,4.1,1.6)):
            z=jaw(x)+1.2; tube(Hn,H(bez([(x,sg*w,z),(x,sg*w,z+l*.5),(x-.4,sg*w,z+l)],5)),np.linspace(.75,.05,5),[1,.95,.82],None,6)
        ball(G,(24.4,sg*3.0,5.2),(2.4,1.9,1.7),H,PALE); ball(La,(26.2,sg*3.2,5.3),(.9,.9,.8),H,[.5,.04,0])
        ball(La,(7.6,sg*6.9,5.6),(2.9,1.7,2.1),H,[.22,.015,0]); ball(E,(8.2,sg*7.6,5.7),(2.0,1.5,1.45),H,[1,.97,.75])
        tube(G,H(bez([(14,sg*4.6,6.2),(10,sg*8.0,9.4),(3,sg*9.4,9.6),(-5,sg*11.5,13)],12)),np.array([.6,1.2,1.6,1.8,1.9,1.9,1.8,1.6,1.3,1,.6,.1]),PALE,IVORY,8)
        main=bez([(1,sg*4.4,8.6),(-6,sg*6,17),(-17,sg*8.5,17),(-27,sg*12,27)],18)
        tube(Hn,H(main),np.linspace(2.3,.12,18)*(1+.10*np.cos(np.arange(18)*math.pi)),PALE*.9,[1,.96,.80],9)
        tube(Hn,H(bez([main[7],main[7]+[-1,sg*2,6],main[7]+[-7,sg*4,11]],9)),np.linspace(1.35,.08,9),IVORY*.9,[1,.96,.8],8)
        w=math.sin(ph+sg*.6)*2.5; w2=math.cos(ph+sg*.6)*3
        tube(Hn,H(bez([(25,sg*4.6,1.8),(35,sg*16,8+w),(16,sg*25,2-w),(-8,sg*22+w2,7+w)],24)),np.linspace(.95,.12,24),PALE,ORG,7)
        for z,(px,pz) in enumerate(((-2,-3),(-4,1),(-5,4.5),(0,-5.5))):   # cheek fins
            tube(G,H(bez([(px,sg*7.4,pz),(px-6,sg*(12-z*.6),pz+.5),(px-13,sg*(15.5-z)+w*.3,pz+1+z)],8)),np.linspace(1.9,.06,8),GOLD,YEL,6,.6)
    for k in range(5): tube(Fi,H(bez([(16+k*1.7,(k-2)*1.0,jaw(17)-1),(12+k*1.5,(k-2)*1.6,jaw(17)-6),(5+k,(k-2)*2+math.sin(ph+k),jaw(17)-10-TJ[k,1]*3)],7)),np.linspace(1.2,.05,7),YEL,ORG,6)
    # mane: long flame locks from the skull and the neck
    for k in range(64):
        t=TJ[k]; a=(t[0]-.5)*TAU*.80; q=t[1]*.10; Pk,Tk,Nk,Bk=frame(q,ph); o=np.cos(a)*Nk+np.sin(a)*Bk; r=float(rad(q)); ln=15+13*t[2]; s=np.sin(ph+t[3]*TAU)*2.6
        sd=np.cross(Tk,o)
        tube(Fi,bez([Pk+o*r*.8+Tk*(4*(1-t[1])),Pk+o*(r+7+3*t[3])-Tk*ln*.25,Pk+o*(r+5)-Tk*ln*.7+sd*s,Pk+o*(r+3.5+4*t[2])-Tk*ln-sd*s],11),np.array([1.1,1.6,1.8,1.8,1.7,1.5,1.25,1,.7,.4,.04])*.92,[1,.70,.17] if k%3 else YEL,RED if k%2 else ORG,6)
    for b,nme,mt in ((Fi,'fire','fire'),(G,'gold2','gold'),(Hn,'horn','horn'),(E,'eye','eye'),(La,'lava2','lava')): b.out(nme,mt)


# fire that follows the spine
M=900; Q=np.random.default_rng(77).random((M,7))
def flames(f,yaw):
    ph=TAU*f/NF; t=(f/NF+Q[:,0])%1; u=Q[:,1]**1.1*.97; P,T,N,B=frame(u,ph); r=rad(u)[:,None]; a=TAU*Q[:,2:3]
    o=np.cos(a)*N+np.sin(a)*B; tt=t[:,None]
    pos=P+o*r*(1.0+.55*tt)+np.array([-1,0,.22])*tt*(16+22*Q[:,3:4])+o*np.sin(TAU*(tt+Q[:,4:5]))*2
    tail=pos+np.array([-1,0,.12])*(6+9*Q[:,3:4])
    w=np.sin(math.pi*np.clip(t*1.05,0,1))**.8*(.55+.6*Q[:,5]); sz=(2.1+2.0*Q[:,6])*(1-.55*t)*DEN*.62
    heat=np.zeros((CW*DEN,)*2); splat(heat,project(pos,yaw),project(tail,yaw),sz,w*.42)
    e=slice(0,95); te=(f/NF+Q[e,4])%1; te2=te[:,None]
    ep=P[e]+o[e]*(r[e]*1.1+te2*(9+17*Q[e,5:6]))+np.array([-1,0,.35])*te2*(22+34*Q[e,6:7]); eq=ep+(np.array([-1,0,.3])*4+o[e]*1.2)*(1.3-te2)
    emb=np.zeros_like(heat); splat(emb,project(ep,yaw),project(eq,yaw),np.full(95,.62*DEN*.7),np.sin(math.pi*te)*1.25)
    return heat,emb
run(build,flames)
