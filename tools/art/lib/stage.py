"""Shared stage: mesh helpers, game camera, light, fire/glow compositing.
run.py loads it, then runs the model file of one version. Sprite and param values come from res.toml."""
import bpy, json, math, os, time
import numpy as np
from mathutils import Vector
JOB=json.loads(os.environ['ART_JOB']); SPR=JOB['sprite']; PARAMS=JOB['params']
DIRS,NF,DEN=SPR['dirs'],SPR['frames'],SPR['density']; CW=SPR['canvas']//DEN; RX,RY=(v/DEN for v in SPR['ref'])
def param(name,default): return PARAMS.get(name,default)
SC=param('size',1.0); GLOW=param('glow',1.0); FIRE=param('fire',1.0); BRIGHT=param('brightness',1.0)
TAU=2*math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); root.scale=(SC,)*3
mats={}
objs=[]
def mesh(name,V,F,mat,col=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).reshape(-1,3).tolist(),[],F)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if col is not None:
        at=me.color_attributes.new('c','FLOAT_COLOR','POINT')
        c=np.ones((len(me.vertices),4)); c[:,:3]=np.asarray(col).reshape(-1,3); at.data.foreach_set('color',c.ravel())
    me.materials.append(mats[mat]); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.parent=root; objs.append(o)
def grid_faces(n,m,closed=True,off=0):
    F=[]
    for i in range(n-1):
        for j in range(m if closed else m-1):
            k=(j+1)%m; F.append((off+i*m+j,off+i*m+k,off+(i+1)*m+k,off+(i+1)*m+j))
    return F
class Batch:
    def __init__(s): s.V=[];s.F=[];s.C=[];s.n=0
    def add(s,V,F,C):
        V=np.asarray(V,float).reshape(-1,3); s.V.append(V); s.F+=[tuple(i+s.n for i in f) for f in F]
        s.C.append(np.broadcast_to(np.asarray(C,float),V.shape)); s.n+=len(V)
    def out(s,name,mat,smooth=True):
        if s.n: mesh(name,np.concatenate(s.V),s.F,mat,np.concatenate(s.C),smooth)
def tube(b,P,r,c0,c1=None,m=8,flat=1.0):
    P=np.asarray(P,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    ref=np.array([0,0,1.]) if abs(T[:,2]).mean()<.8 else np.array([0,1.,0])
    A=np.cross(T,ref); A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-9; D=np.cross(A,T)
    a=np.linspace(0,TAU,m,endpoint=False); r=np.asarray(r,float)
    V=P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*A[:,None]*flat+np.sin(a)[None,:,None]*D[:,None])
    t=np.linspace(0,1,n)[:,None,None]; c0=np.array(c0,float); c1=c0 if c1 is None else np.array(c1,float)
    C=np.broadcast_to(c0*(1-t)+c1*t,V.shape).reshape(-1,3)
    b.add(V,grid_faces(n,m)+[tuple(range(m))[::-1],tuple((n-1)*m+i for i in range(m))],C)
def bez(p,n=12):
    p=[np.array(q,float) for q in p]; t=np.linspace(0,1,n)[:,None]
    if len(p)==3: return (1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2]
    return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
def loft(b,secs,H,col,m=24,e=2.4):
    a=np.linspace(0,TAU,m,endpoint=False); V=[]
    q=lambda w:np.sign(w)*np.abs(w)**(2/e)
    for x,z,w,h in secs: V.append(np.stack([np.full(m,x),w*q(np.cos(a)),z+h*q(np.sin(a))],-1))
    n=len(V); b.add(H(np.array(V)),grid_faces(n,m)+[tuple(range(m))[::-1],tuple((n-1)*m+i for i in range(m))],col)
def ball(b,c,r,H,col):
    a=np.linspace(0,TAU,12,endpoint=False); p=np.linspace(.02,math.pi-.02,8)
    V=np.stack([np.sin(p)[:,None]*np.cos(a),np.sin(p)[:,None]*np.sin(a),np.cos(p)[:,None]*np.ones(12)],-1)*np.array(r)+np.array(c)
    b.add(H(V),grid_faces(8,12),col)

def clear():
    for o in objs:
        me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    objs.clear()
def material(name,metal,rough,emit,base=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes.get('Principled BSDF')
    a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='c'
    nt.links.new(a.outputs[0],p.inputs['Base Color']); nt.links.new(a.outputs[0],p.inputs['Emission Color'])
    p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough; p.inputs['Emission Strength'].default_value=emit
    mats[name]=m
# scene: camera 30 degrees above the ground, as in the game
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [i.identifier for i in sc.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x=sc.render.resolution_y=CW*DEN; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
sc.eevee.taa_render_samples=24; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(1,.55,.25,1); bg.inputs[1].default_value=.35
el=math.radians(30); fwd=Vector((0,math.cos(el),-math.sin(el))); up=Vector((0,math.sin(el),math.cos(el)))
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=CW; cd.clip_end=3000; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam)
cam.location=up*(RY-CW/2)+Vector(((CW/2-RX),0,0))-fwd*1000; cam.rotation_euler=(math.radians(60),0,0); sc.camera=cam
def sun(dirv,e,c):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=Vector(dirv).to_track_quat('-Z','Y').to_euler()
sun((.5,.55,-1),3.4,(1,.93,.78)); sun((-.9,.2,-.15),1.5,(1,.45,.15)); sun((0,-1,-.25),1.6,(1,.7,.35))


# 2D fire and glow
def blur(a,s):
    r=int(3*s)+1; k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); n=a.shape[0]
    fk=np.fft.rfft(k,n+2*r); g=lambda x:np.fft.irfft(np.fft.rfft(x,n+2*r,axis=0)*fk[:,None],n+2*r,axis=0)[r:r+n]
    return np.maximum(g(g(a).T).T,0)
yy,xx=np.mgrid[0:CW*DEN,0:CW*DEN]
def project(P,yaw):
    c,s=math.cos(yaw),math.sin(yaw); x=P[:,0]*c-P[:,1]*s; y=P[:,0]*s+P[:,1]*c
    return np.stack([(RX+x*SC)*DEN,(RY-(y*.5+P[:,2]*.8660254)*SC)*DEN],-1)
def splat(I,p,q,sz,w):
    for (x,y),(x2,y2),s,v in zip(p,q,sz,w):
        if v<.01: continue
        r=int(3*s+max(abs(x2-x),abs(y2-y)))+2; X,Y=int(x),int(y); a,b,c,d=max(Y-r,0),min(Y+r+1,I.shape[0]),max(X-r,0),min(X+r+1,I.shape[1])
        if a>=b or c>=d: continue
        gx=xx[a:b,c:d]-x; gy=yy[a:b,c:d]-y; vx,vy=x2-x,y2-y; l2=vx*vx+vy*vy+1e-6; t=np.clip((gx*vx+gy*vy)/l2,0,1)
        I[a:b,c:d]+=v*(1-.75*t)*np.exp(-.5*((gx-vx*t)**2+(gy-vy*t)**2)/(s*s))
def lerp(x,xs,cs): return np.stack([np.interp(x,xs,[c[i] for c in cs]) for i in range(3)],-1)
def over(ct,at,cb,ab):
    ao=at+ab*(1-at); return (ct*at[...,None]+cb*(ab*(1-at))[...,None])/np.maximum(ao,1e-6)[...,None],ao
def run(build,flames=None,fade=None):
    """build(frame) makes the meshes, head toward +X. flames(frame,yaw) returns (heat,embers) or None. fade(frame): how solid the meshes are, 0 to 1."""
    t0=time.time(); OUT=JOB['out']; n=CW*DEN
    for f in JOB['do_frames']:
        clear(); build(f)
        for d in JOB['do_dirs']:
            a=TAU*d/DIRS; yaw=math.atan2(-math.cos(a)/.5,-math.sin(a)) if DIRS>1 else 0.0; root.rotation_euler=(0,0,yaw)
            p=f'{OUT}/raw_{d:02}_{f:02}.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
            im=bpy.data.images.load(p); buf=np.empty(n*n*4,np.float32); im.pixels.foreach_get(buf); bpy.data.images.remove(im); os.remove(p)
            X=buf.reshape(n,n,4)[::-1].astype(float); al=X[...,3]*(fade(f) if fade else 1); col=X[...,:3]*BRIGHT
            heat,emb=flames(f,yaw) if flames else (np.zeros((n,n)),)*2; heat=heat*FIRE
            hv=1-np.exp(-1.15*heat)
            fc=lerp(hv,[0,.25,.55,.85,1],param('fire_colors',[(.80,.10,.0),(.96,.27,.02),(1,.52,.08),(1,.78,.28),(1,.92,.58)])); fa=np.clip(hv*1.05-.03,0,.92)
            g1=blur(al,5*DEN/2); g2=blur(al,13*DEN/2); ga=np.clip((.50*g1+.50*g2)*GLOW,0,.62)
            gc=lerp(g2,[0,.3,.8],param('glow_colors',[(1,.36,.05),(1,.50,.10),(1,.62,.18)]))
            c,A=over(fc,fa,gc,ga); c,A=over(col,al,c,A)
            c=c+(fc*(hv*.13*al)[...,None])
            if param('fire_front',0): c,A=over(fc,fa*param('fire_front',0),c,A)   # part of the fire burns before the body
            c,A=over(np.broadcast_to(np.array(param('ember_color',[1,.80,.34])),c.shape),np.clip(emb,0,1),c,A)
            np.save(f'{OUT}/f_{d:02}_{f:02}.npy',np.concatenate([np.clip(c,0,1)*255,A[...,None]*255],-1).round().astype(np.uint8))
    print('DONE',round(time.time()-t0,1))
