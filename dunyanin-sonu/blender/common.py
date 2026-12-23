"""Ortak Blender yardimcilari: dugum ifadeleri, dunya, atmosfer, kaya, kent."""
import bpy, os, math, numpy as np
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET=lambda n: os.path.join(ROOT,'assets',n)

class T:
    """Dugum agacini Python ifadeleriyle kurmak icin ince sarmalayici."""
    def __init__(s,tree,clear=True):
        s.t=tree
        if clear: tree.nodes.clear()
    def n(s,typ,_out=0,_props=None,**inp):
        nd=s.t.nodes.new(typ)
        for k,v in (_props or {}).items(): setattr(nd,k,v)
        for k,v in inp.items():
            k=int(k[1:]) if k[0]=='i' and k[1:].isdigit() else k.replace('_',' ')
            s.link(v,nd.inputs[k])
        return S(s,nd.outputs[_out],nd)
    def link(s,v,sock):
        if isinstance(v,S): s.t.links.new(v.s,sock)
        else: sock.default_value=v
    def m(s,op,*a,clamp=False):
        return s.n('ShaderNodeMath',_props=dict(operation=op,use_clamp=clamp),**{f'i{i}':v for i,v in enumerate(a)})
    def vm(s,op,*a,out=0):
        return s.n('ShaderNodeVectorMath',out,dict(operation=op),**{f'i{i}':v for i,v in enumerate(a)})
    def smooth(s,a,b,x):
        return s.n('ShaderNodeMapRange',_props=dict(interpolation_type='SMOOTHSTEP'),Value=x,From_Min=a,From_Max=b)
    def noise(s,vec,scale,detail=5,rough=.55,dist=0.,out=0):
        return s.n('ShaderNodeTexNoise',out,Vector=vec,Scale=scale,Detail=detail,Roughness=rough,Distortion=dist)
    def ramp(s,x,stops):
        r=s.n('ShaderNodeValToRGB',Fac=x); e=r.node.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for el,(p,c) in zip(e,stops):
            el.position=p; el.color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        return r
    def mix(s,f,a,b):
        nd=s.t.nodes.new('ShaderNodeMix'); nd.data_type='RGBA'
        s.link(f,nd.inputs[0]); s.link(a,nd.inputs[6]); s.link(b,nd.inputs[7]); return S(s,nd.outputs[2],nd)
    def add(s,a,b): return s.n('ShaderNodeAddShader',i0=a,i1=b)
    def mixs(s,f,a,b): return s.n('ShaderNodeMixShader',i0=f,i1=a,i2=b)
    def emit(s,c,st): return s.n('ShaderNodeEmission',Color=c,Strength=st)
    def transp(s): return s.n('ShaderNodeBsdfTransparent')
    def val(s,name,v):
        r=s.n('ShaderNodeValue'); r.node.name=name; r.node.outputs[0].default_value=v; return r
    def geo(s,out): return S(s,*(lambda nd:(nd.outputs[out],nd))(s.t.nodes.new('ShaderNodeNewGeometry')))
    def tc(s,out): return S(s,*(lambda nd:(nd.outputs[out],nd))(s.t.nodes.new('ShaderNodeTexCoord')))
    def sep(s,v):
        r=s.n('ShaderNodeSeparateXYZ',Vector=v); return [S(s,o,r.node) for o in r.node.outputs]
    def xyz(s,x,y,z): return s.n('ShaderNodeCombineXYZ',X=x,Y=y,Z=z)
    def bump(s,h,strength,dist): return s.n('ShaderNodeBump',Height=h,Strength=strength,Distance=dist)
    def bsdf(s,**k): return s.n('ShaderNodeBsdfPrincipled',**k)
    def out(s,sh,world=False):
        o=s.t.nodes.new('ShaderNodeOutputWorld' if world else 'ShaderNodeOutputMaterial'); s.link(sh,o.inputs[0])
class S:
    def __init__(s,t,sock,node): s.t,s.s,s.node=t,sock,node
    def __add__(a,b): return a.t.m('ADD',a,b)
    __radd__=__add__
    def __mul__(a,b): return a.t.m('MULTIPLY',a,b)
    __rmul__=__mul__
    def __sub__(a,b): return a.t.m('SUBTRACT',a,b)
    def __rsub__(a,b): return a.t.m('SUBTRACT',b,a)
    def __pow__(a,b): return a.t.m('POWER',a,b)

def mat(name):
    m=bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes=True
    return m,T(m.node_tree)
def setval(m,name,v): m.node_tree.nodes[name].outputs[0].default_value=v

def reset(w,h,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; r=sc.render
    r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; c.transparent_max_bounces=12; c.sample_clamp_indirect=4
    c.caustics_reflective=c.caustics_refractive=False
    r.use_persistent_data=True; r.resolution_x,r.resolution_y=w,h; r.fps=24
    r.image_settings.file_format='PNG'; r.image_settings.compression=30
    sc.view_settings.view_transform='AgX'
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print('look',e)
    if sc.world is None: sc.world=bpy.data.worlds.new('w')
    if sc.world.node_tree is None: sc.world.use_nodes=True
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
    cam.data.clip_end=5000
    return sc,cam
def look(cam,pos,tgt,roll=0):
    cam.location=pos; q=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y'); e=q.to_euler(); 
    from mathutils import Quaternion
    cam.rotation_euler=(q@Quaternion((0,0,1),roll)).to_euler()
def mesh(name,v,f,m=None,smooth=False):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32); me.from_pydata(v.tolist(),[],[list(map(int,q)) for q in f]); 
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def sphere(name,r,m,seg=192):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r); o=bpy.context.object; o.name=name
    o.data.shade_smooth(); o.data.materials.append(m); return o
def sun(d,strength,color,angle=.01):
    """d: isigin geldigi yon"""
    l=bpy.data.lights.new('sun','SUN'); l.energy=strength; l.color=color; l.angle=angle
    o=bpy.data.objects.new('sun',l); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); return o
def ll(lon,lat):
    a,b=math.radians(lon),math.radians(lat); return Vector((math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)))
def ss(a,b,x):
    t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)

# --- vektorel 3B gurultu
_P=np.random.default_rng(3).random((64,64,64)).astype(np.float32)
def vnoise(p):
    i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                w=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
                r=r+w*_P[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]
    return r
def fbm(p,o=5):
    r=0;a=.5
    for k in range(o): r=r+a*vnoise(p*2**k+k*17.3); a*=.5
    return r

def stars_world(strength=1.):
    t=T(bpy.context.scene.world.node_tree)
    e=t.n('ShaderNodeTexEnvironment',Vector=t.tc('Generated')); e.node.image=bpy.data.images.load(ASSET('stars.jpg'))
    t.out(t.n('ShaderNodeBackground',Color=e,Strength=strength),True)

def earth_dir(t):
    x,y,z=t.sep(t.tc('Object')); return t.xyz(x,y*-1.,z)
def tex(t,vec,name):
    e=t.n('ShaderNodeTexEnvironment',Vector=vec); e.node.image=bpy.data.images.load(ASSET(name),check_existing=True); return e
def earth(R,sund):
    sd=tuple(Vector(sund).normalized())
    m,t=mat('earth'); d=earth_dir(t); day=tex(t,d,'earth-blue-marble.jpg'); ngt=tex(t,d,'earth-night.jpg')
    c=t.n('ShaderNodeSeparateColor',Color=day).node.outputs
    r,g,b=[S(t,o,None) for o in c]
    water=t.smooth(.02,.12,b-r*1.15)
    land=t.n('ShaderNodeHueSaturation',Saturation=1.15,Value=1.5,Color=day)
    fine=t.noise(t.tc('Object'),6./R*10,3,.6)
    base=t.mix(water,land,(.004,.018,.055,1))
    nb=t.bump(r*3.+fine*.5,.22,.05*R/10)
    nd=t.vm('DOT_PRODUCT',t.geo('Normal'),sd,out=1)
    dark=t.smooth(.10,-.12,nd)
    nl=t.n('ShaderNodeSeparateColor',Color=ngt).node.outputs
    lights=t.smooth(.04,.45,S(t,nl[0],None))
    bs=t.bsdf(Base_Color=base,Roughness=t.m('MULTIPLY_ADD',water,-.55,.9),Normal=nb)
    bs.node.inputs['Specular IOR Level'].default_value=.4
    k=t.val('LIGHTS',7.)
    t.out(t.add(bs,t.emit((1,.62,.28,1),lights*dark*k)))
    o=sphere('earth',R,m)
    m,t=mat('cloud'); p=t.tc('Object'); s=1/R
    e=tex(t,earth_dir(t),'clouds.jpg'); e.node.image.colorspace_settings.name='Non-Color'; dens=S(t,t.n('ShaderNodeSeparateColor',Color=e).node.outputs[0],None)
    bs=t.n('ShaderNodeBsdfDiffuse',Color=(.92,.94,.97,1),Normal=t.bump(dens,.5,.10*R/10))
    t.out(t.mixs(dens*.95,t.transp(),bs)); cl=sphere('cloud',R*1.006,m)
    m,t=mat('atmo'); N=t.geo('Normal'); f=t.m('ABSOLUTE',t.vm('DOT_PRODUCT',N,t.geo('Incoming'),out=1))
    rmp=t.ramp(f,[(0,0),(.08,.05),(.16,.3),(.219,1.),(.30,.5),(.5,.16),(1,.05)])
    lit=t.smooth(-.12,.40,t.vm('DOT_PRODUCT',N,sd,out=1))
    col=t.ramp(lit,[(0,(.8,.25,.10)),(.14,(.6,.38,.36)),(.32,(.2,.48,1)),(1,(.16,.42,1))])
    e=t.emit(col,rmp*lit*1.5); g=t.add(t.transp(),e)
    t.out(t.mixs(t.geo('Backfacing'),g,t.transp())); at=sphere('atmo',R*1.025,m)
    at.visible_shadow=False
    return o,cl,at

def rock(name,r,m,seed=0,sub=6,craters=14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; o.name=name; me=o.data
    n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    rng=np.random.default_rng(seed); of=rng.uniform(0,30,3)
    h=1+.75*(fbm(v*1.1+of,3)-.45)+.30*(fbm(v*4+of,6)-.5)
    for _ in range(craters):
        c=rng.normal(size=3); c/=np.linalg.norm(c); s=rng.uniform(.06,.30); d=np.linalg.norm(v-c,axis=1)/s
        h+=s*(.28*np.exp(-((d-1)/.22)**2)-.30*np.clip(1-d*d,0,1))
    v=v*h[:,None]*rng.uniform(.75,1.15,3)*r
    me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.update(); me.shade_smooth(); me.materials.append(m); return o
def rock_mat(hot=False):
    m,t=mat('rock'); p=t.tc('Object'); a=t.noise(p,3.,6,.65); b=t.noise(p,16.,4,.7)
    col=t.ramp(a,[(.3,(.035,.03,.027)),(.55,(.13,.105,.088)),(.75,(.24,.20,.165))])
    bs=t.bsdf(Base_Color=col,Roughness=.95,Normal=t.bump(a*.6+b*.5,.9,.12))
    sh=bs
    if hot:
        v=t.n('ShaderNodeTexVoronoi',Vector=t.vm('MULTIPLY_ADD',t.noise(p,3.,4,out=1),(.5,.5,.5),p),Scale=2.2,_props=dict(feature='DISTANCE_TO_EDGE'))
        k=t.val('HEAT',6.); sh=t.add(bs,t.emit((1,.17,.02,1),t.smooth(.03,0.,v)*t.smooth(.55,.68,a)*k))
    t.out(sh); return m

# --- kent (birim = 10 m)
def bld_mat(lit=.45):
    m,t=mat('bld'); p=t.tc('Object'); x,y,z=t.sep(p); nx,ny,nz=t.sep(t.tc('Normal'))
    side=t.m('GREATER_THAN',t.m('ABSOLUTE',ny),.5); u=t.n('ShaderNodeMix',Factor=side,A=y,B=x)
    top=t.m('GREATER_THAN',t.m('ABSOLUTE',nz),.5)
    U=u*4.6; Z=z*3.6; rnd=t.n('ShaderNodeObjectInfo').node.outputs['Random']; rnd=S(t,rnd,None)
    cell=t.xyz(t.m('FLOOR',U),t.m('FLOOR',Z),rnd*97.+side*5.)
    w=t.n('ShaderNodeTexWhiteNoise',Vector=cell); fx=t.m('FRACT',U); fz=t.m('FRACT',Z)
    win=t.m('GREATER_THAN',fx,.18)*t.m('LESS_THAN',fx,.82)*t.m('GREATER_THAN',fz,.3)*t.m('LESS_THAN',fz,.8)*(1.-top)
    k=t.val('POWER',1.)
    flo=t.n('ShaderNodeTexWhiteNoise',Vector=t.xyz(rnd*31.,t.m('FLOOR',Z),7.))
    on=t.m('GREATER_THAN',w+(flo-.5)*.35+(rnd-.5)*.30,1-lit)*win
    c2=t.n('ShaderNodeTexWhiteNoise',Vector=t.vm('ADD',cell,(3.3,1.7,9.1)))
    warm=t.mix(c2,(1,.55,.22,1),(1,.82,.6,1))
    base=t.mix(win,t.mix(rnd,(.05,.05,.055,1),(.16,.14,.125,1)),(.015,.02,.03,1))
    bs=t.bsdf(Base_Color=base,Roughness=t.m('MULTIPLY_ADD',win,-.55,.75))
    t.out(t.add(bs,t.emit(warm,on*k*(c2*c2*2.6+.25)))); return m
def box(x0,x1,y0,y1,z0,z1,V,F):
    b=len(V); V+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    F+=[[b+i for i in q] for q in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7))]
def city(m,seed=1,xr=95,rows=13,keep=None,hmax=1.):
    rng=np.random.default_rng(seed); out=[]
    for j in range(rows):
        for x in np.arange(-xr,xr,4.6):
            px=x+rng.uniform(-.7,.7); py=2+j*5+rng.uniform(-.6,.6)
            if rng.random()<.1 or (keep and not keep(px,py)): continue
            c=math.exp(-((px+12)/30)**2)*.9+math.exp(-((px-48)/16)**2)*.55
            h=(1.5+rng.gamma(2.,1.3)+c*rng.uniform(4,21)*(.55+.45*min(1,j/3)))*hmax
            a,b=rng.uniform(1.2,1.9,2); V,F=[],[]; style=rng.random()
            box(-a,a,-b,b,-1,h*(.72 if style<.5 and h>8 else 1),V,F)
            if style<.5 and h>8:
                box(-a*.72,a*.72,-b*.72,b*.72,h*.72,h*.93,V,F); box(-a*.4,a*.4,-b*.4,b*.4,h*.93,h,V,F)
                if style<.22: box(-.06,.06,-.06,.06,h,h*1.2,V,F)
            else:
                for _ in range(2):
                    q,r=rng.uniform(-.6,.4,2); box(q*a,q*a+.5,r*b,r*b+.5,h,h+rng.uniform(.2,.5),V,F)
            o=mesh('b',V,F,m); o.location=(px,py,0); o['h']=h; o['r']=rng.random(); out.append(o)
    return out
