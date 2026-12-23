"""python shots.py --shot 1 --out DIR [--scale 1] [--spp 24] [--frames 0,60] [--part 0/2]"""
import sys, os, argparse, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
W,H=1920,804; FPS=24
N={1:132,2:138,4:132,6:192}
SUN=ll(-75,14)

def shot1(sc,cam):
    """Yorunge: asteroit Dunya'ya dogru."""
    stars_world(.9); sun(SUN,4.2,(1,.95,.88)); R=10
    e,cl,at=earth(R,SUN)
    A=rock('ast',1.,rock_mat(),4,7,26); hit=ll(-31,19)*R
    small=[]; rng=np.random.default_rng(2); rm=A.data.materials[0]
    protos=[rock(f'p{i}',1.,rm,20+i,4,5) for i in range(4)]
    for i in range(70):
        o=bpy.data.objects.new('s',protos[i%4].data); sc.collection.objects.link(o)
        o.scale=[float(rng.pareto(2.2)*.03+.012)]*3; small.append((o,rng.normal(size=3)*[2.1,2.1,1.1],rng.uniform(-3,3,3)))
    for p in protos: p.hide_render=True
    cd=ll(-12,16); side=cd.cross(Vector((0,0,1))).normalized(); up=side.cross(cd).normalized(); cam.data.lens=36
    def upd(f):
        u=f/N[1]; e_=u*u*(3-2*u)
        look(cam,cd*(27-2.2*u)+side*(-3.5+1.2*u)+up*1.2,side*(3.2-1.8*u)+up*(.8-.5*u),.10-.05*u)
        start=cd*24.0+side*(-2.9)+up*1.15; end=hit*1.28
        p=start.lerp(end,.0+.93*u**1.7); A.location=p; A.scale=[.60]*3
        A.rotation_euler=(.4+u*1.3,.2+u*.9,u*1.1)
        for o,off,r in small: o.location=p+Vector(off*(1+.3*u)); o.rotation_euler=r*(1+u)
        cl.rotation_euler=(0,0,.015*u)
    return upd

def water(strength=.5):
    m,t=mat('water'); p=t.tc('Object'); x,y,z=t.sep(p); T_=t.val('TIME',0.)
    a=t.noise(t.xyz(x*.5+T_*.15,y*1.1+T_*.5,T_*.35),.55,5,.6); b=t.noise(t.xyz(x*.7,y*1.3-T_*.3,T_*.5),2.6,4,.6)
    t.out(t.bsdf(Base_Color=(.006,.013,.018,1),Roughness=.07,Normal=t.bump(a*1.+b*.22,strength,.42)))
    return m
def dusk_world(top,mid,hor,cloudc,haze=1.):
    t=T(bpy.context.scene.world.node_tree); d=t.tc('Generated'); x,y,z=t.sep(d); k=t.val('SKY',1.); T_=t.val('TIME',0.)
    g=t.ramp(z,[(0,hor),(.10,mid),(.5,top)])
    zz=t.m('MAXIMUM',z,.02)+.09; q=t.xyz(t.m('DIVIDE',x,zz)+T_,t.m('DIVIDE',y,zz),0.)
    c=t.smooth(.47,.74,t.noise(q,.55,8,.6,.4))*t.smooth(.01,.16,z)
    t.out(t.n('ShaderNodeBackground',Color=t.mix(c*.85,g,cloudc),Strength=k),True)
    return bpy.context.scene.world

def shot2(sc,cam):
    """Sahil kenti: ates topu gokyuzunu yarar."""
    w=dusk_world((.008,.018,.05),(.09,.075,.13),(.95,.36,.15),(.10,.055,.07,1))
    wm=water(); mesh('sea',[(-900,-300,0),(900,-300,0),(900,1.0,0),(-900,1.0,0)],[(0,1,2,3)],wm)
    lm,t=mat('land'); t.out(t.bsdf(Base_Color=(.02,.02,.02,1),Roughness=1.)); mesh('land',[(-900,.6,.25),(900,.6,.25),(900,900,.25),(-900,900,.25)],[(0,1,2,3)],lm)
    bm=bld_mat(.20); city(bm,3,hmax=.78)
    # tepeler
    nx=240; xs=np.linspace(-420,420,nx); hs=9+44*fbm(np.stack([xs*.013+4,xs*0+2.2,xs*0],1),6)**1.6
    V=[(x,190,-1) for x in xs]+[(x,205,h) for x,h in zip(xs,hs)]; mesh('hill',V,[(i,i+1,nx+i+1,nx+i) for i in range(nx-1)],lm)
    # ates topu + iz
    hm,t=mat('head'); hk=t.val('H',60.); t.out(t.emit((1,.62,.30,1),hk)); head=sphere('head',1.,hm,48)
    tm,t=mat('trail'); u,v,_=t.sep(t.tc('UV')); tt=t.val('TIME',0.); k=t.val('K',1.)
    nz=t.noise(t.xyz(u*7.+tt*2.2,v*2.2,tt*.6),1.6,8,.62,.6); r=t.m('DIVIDE',t.m('ABSOLUTE',v-.5)*2.,t.m('POWER',t.m('MINIMUM',t.m('DIVIDE',u,.09)+.0001,1.),.5))
    wd=t.m('POWER',1.-u,.8)  # u=0 bas, 1 kuyruk
    ed=t.smooth(1.,.05,r+(nz-.5)*1.1*t.smooth(0.,.35,u)); core=t.smooth(.42,0.,r+(nz-.5)*.5)
    fade=t.m('POWER',1.-u,2.1); I=ed*fade
    col=t.ramp(u+(1.-core)*.35,[(0,(1,.80,.5)),(.22,(1,.42,.10)),(.5,(.85,.13,.02)),(1,(.18,.03,.015))])
    em=t.emit(col,(core*13.+ed*2.2)*fade*k); smoke=t.n('ShaderNodeBsdfDiffuse',Color=(.12,.08,.07,1))
    t.out(t.add(t.mixs(I*.6*t.smooth(.1,.5,u),t.transp(),smoke),em))
    tr=mesh('trail',[(0,0,-1),(1,0,-1),(1,0,1),(0,0,1)],[(0,1,2,3)],tm)
    uvl=tr.data.uv_layers.new(name='UVMap'); 
    for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)]): uvl.data[i].uv=q
    tr.visible_shadow=False
    # kopan parcalar
    rng=np.random.default_rng(5); fr=[(sphere('f',1.,hm,16),rng.uniform(.0,1.),rng.normal(),rng.uniform(.25,.7)) for _ in range(9)]
    L=sun((0,1,.4),0.,(1,.55,.25),.03); fillL=sun((-.6,-.5,.6),.12,(.5,.6,1),.3)
    cam.data.lens=27; P0=Vector((-250,330,250)); P1=Vector((78,330,34))
    def pos(u): return P0.lerp(P1,.12+.88*u)+Vector((0,0,-14*math.sin(math.pi*u)*.6))
    def upd(f):
        s=f/FPS; u=min(1.,(f/126.)**1.25); T1=s
        look(cam,(-9+4*u,-62+7*u,2.1+.5*u),(2+5*u,60,30-7*u),.02*math.sin(s*.9))
        if f>96: cam.rotation_euler.x+=.0025*math.sin(f*2.3)*(f-96)/30; cam.rotation_euler.y+=.002*math.sin(f*3.1)*(f-96)/30
        p=pos(u); head.location=p; g=2.2+4.2*u; head.scale=[g]*3; setval(hm,'H',45+80*u)
        d=(pos(u)-pos(max(0,u-.02))) if u>.02 else P1-P0; d.y=0; d.normalize(); a=math.atan2(-d.z,-d.x)
        ln=130+110*u; tr.location=p+Vector((0,1.5,0))-Vector((-d.x,0,-d.z))*g*.9; tr.scale=(ln,1,g*4.2); tr.rotation_euler=(0,-a,0)
        setval(tm,'TIME',s); setval(tm,'K',1+.12*math.sin(f*1.9))
        for o,q,n_,z_ in fr:
            lag=(q*40+8)*(.4+u); o.location=p-d*lag+Vector((-d.z,0,d.x))*n_*(1+lag*.10); o.scale=[z_*(.5+.8*u)]*3
        L.data.energy=.25+3.6*u**1.6; L.rotation_euler=Vector((p.x,p.y-60,p.z+25)).to_track_quat('Z','Y').to_euler()
        fl=ss(126,134,f)
        setval(wm,'TIME',s); w.node_tree.nodes['SKY'].outputs[0].default_value=.8+1.0*u**2+26*fl**2; w.node_tree.nodes['TIME'].outputs[0].default_value=s*.03
        setval(bm,'POWER',1.25*(1 if f<104 else (0.15 if (f//3)%2 else .8)) if f<118 else .04)
        if fl>0: setval(hm,'H',200); head.scale=[g*(1+9*fl)]*3
    return upd

def shot4(sc,cam):
    """Tsunami kenti yutar."""
    w=dusk_world((.05,.018,.012),(.24,.075,.03),(1.0,.36,.10),(.05,.022,.018,1))
    lm,t=mat('land'); t.out(t.bsdf(Base_Color=(.03,.027,.025,1),Roughness=.8)); mesh('land',[(-900,-1,.05),(900,-1,.05),(900,900,.05),(-900,900,.05)],[(0,1,2,3)],lm)
    wm=water(.6); mesh('sea',[(-900,-900,0),(900,-900,0),(900,-1,0),(-900,-1,0)],[(0,1,2,3)],wm)
    bm=bld_mat(.05); B=city(bm,3,rows=14,keep=lambda x,y: not(abs(x-2)<6.5) and not(y>42 and abs(x-2)<13),hmax=.9)
    # dalga yuzeyi: u dalga boyunca, s profil boyunca
    m,t=mat('wave'); at=t.n('ShaderNodeAttribute',_props=dict(attribute_name='st'),_out=1); X,sv,cr=t.sep(at); tt=t.val('TIME',0.)
    st=t.noise(t.xyz(X*.2,sv*3.6-tt*.6,tt*.12),1.,6,.66,.7); fi=t.noise(t.xyz(X*.9,sv*15.-tt*3.2,tt*.3),1.,6,.68,.4)
    foam=t.smooth(.50,.66,st*.55+fi*.45+t.smooth(.62,.97,sv)*.24+t.smooth(.20,.0,sv)*.26)
    body=t.ramp(sv,[(0,(.006,.013,.014)),(.6,(.012,.042,.042)),(.95,(.05,.15,.13))])
    bs=t.bsdf(Base_Color=t.mix(foam,body,(.62,.58,.54,1)),Roughness=t.m('MULTIPLY_ADD',foam,.65,.13),Normal=t.bump(st*1.+fi*.55,.85,1.3))
    glow=t.emit((.10,.20,.13,1),t.smooth(.72,1.,sv)*(1.-foam)*.30)
    t.out(t.add(bs,glow))
    nu,ns=420,230; ug=np.linspace(-170,170,nu); sg=np.linspace(0,1,ns); U,Sg=np.meshgrid(ug,sg)
    idx=np.arange(nu*ns).reshape(ns,nu); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
    wv=mesh('wave',np.stack([U,Sg,Sg],-1).reshape(-1,3),F,m,True)
    a=wv.data.attributes.new('st','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.stack([U,Sg,Sg],-1).astype(np.float32).ravel())
    # sprey: kucuk damla kumeleri
    sm,t=mat('spray'); lw=t.m('ABSOLUTE',t.vm('DOT_PRODUCT',t.geo('Normal'),t.geo('Incoming'),out=1)); nn=t.noise(t.geo('Position'),.9,3,.7)
    t.out(t.mixs(t.smooth(.25,1.,lw)*t.smooth(.36,.66,nn)*.36,t.transp(),t.bsdf(Base_Color=(.75,.68,.62,1),Roughness=1.)))
    rng=np.random.default_rng(9); base=sphere('sp',1.,sm,24); base.hide_render=True; sp=[]
    for i in range(210):
        o=bpy.data.objects.new('sp',base.data); sc.collection.objects.link(o); o.visible_shadow=False
        sp.append((o,rng.uniform(-90,90),rng.random(),rng.random(),rng.uniform(1.,3.4),i%3))
    # kacan araclar
    hl,t=mat('hl'); t.out(t.emit((1,.85,.6,1),7.)); cb,t=mat('car'); t.out(t.bsdf(Base_Color=(.04,.04,.05,1),Roughness=.3)); cars=[]
    for i in range(34):
        V,F=[],[]; box(-.11,.11,-.24,.24,.03,.10,V,F); box(-.09,.09,-.14,.10,.10,.16,V,F); n0=len(F)
        box(-.10,-.05,.24,.25,.06,.09,V,F); box(.05,.10,.24,.25,.06,.09,V,F); o=mesh('car',V,F,cb); o.data.materials.append(hl)
        for q in list(o.data.polygons)[n0:]: q.material_index=1
        cars.append((o,2+[-1.5,-.9,-.3,.3,.9,1.5][i%6]+rng.uniform(-.08,.08),rng.uniform(-6,46),rng.uniform(1.2,3.2)))
    # gokten yagan kor parcalar
    em,t=mat('ember'); t.out(t.emit((1,.36,.08,1),22.)); eb=[]
    cone=mesh('cone',[(0,0,0),(.10,0,.4),(-.05,.09,.4),(-.05,-.09,.4),(0,0,9)],[(0,1,2),(0,2,3),(0,3,1),(1,4,2),(2,4,3),(3,4,1)],em); cone.hide_render=True
    for i in range(26):
        o=bpy.data.objects.new('e',cone.data); sc.collection.objects.link(o); eb.append((o,rng.uniform(-150,150),rng.uniform(-420,-190),rng.random(),rng.uniform(.8,1.9)))
    sun((.35,-1,.42),3.4,(1,.55,.27),.04); sun((-.35,1,.6),1.7,(.75,.66,.68),.4); cam.data.lens=25
    def wave(f):
        s=f/FPS; y0=-118+172*(f/N[4])**1.35; H0=20+15*ss(0,90,f)
        hh=H0*(1+.20*(fbm(np.stack([U*.022+3,U*0+s*.05,U*0],-1),3)-.45)*2); yy=y0+14*(fbm(np.stack([U*.018+9,U*0,U*0+s*.06],-1),3)-.45)-(U*.05)**2*.22
        q=Sg; c=np.clip((q-.72)/.28,0,1)
        z=hh*(np.sin(np.clip(q/.86,0,1)*np.pi/2)**1.25 - .16*c**2.2); y=yy+13*(1-q)**2.2*1.0-13*.18*np.sin(q*np.pi)+hh*.34*c**1.7
        p=np.stack([U*.13,q*5-s*.55,U*0+s*.3],-1); n1=fbm(p,5)-.47; n2=fbm(np.stack([U*.5,q*14-s*1.6,U*0+s*.6],-1),4)-.47
        e=np.sin(np.clip(q*1.0,0,1)*np.pi)**.5*.8+.35*c+.3
        y=y+(n1*6.5+n2*1.7)*e; z=z+(n1*2.2+n2*1.2)*e*np.clip(q*4,0,1)+c*n2*2.6
        return y,z,yy,hh
    def upd(f):
        s=f/FPS; y,z,yy,hh=wave(f)
        wv.data.vertices.foreach_set('co',np.stack([U,y,z],-1).astype(np.float32).ravel()); wv.data.update(); setval(m,'TIME',s); setval(wm,'TIME',s)
        front=lambda x: float(np.interp(x,ug,yy[0]))+9
        for o in B:
            d=front(o.location.x)-(o.location.y-2); 
            if d>0:
                k=min(1,d/20); o.rotation_euler=(-1.25*k**1.6,(o['r']-.5)*.7*k,0); o.location.z=-o['h']*.45*k**1.4
        for o,x,p,q,g,kind in sp:
            ph=(p+s*(.5+.4*q))%1; i=int(np.clip((x+170)/340*(nu-1),0,nu-1))
            if kind: Y=float(y[2,i])+1+5*ph; Zz=.4+7*ph*q+3.*math.sin(ph*3.14)
            else: Y=float(y[-1,i])-1.-8*ph; Zz=float(z[-1,i])+3.4*math.sin(ph*2.6)*q+.3
            o.location=(x+3*(q-.5)*ph,Y,Zz); gg=g*(.55+1.1*ph)*math.sin(math.pi*min(1,ph*1.02+.03))**.6 if ph<.97 else .01; o.scale=(gg*1.25,gg,gg*.8)
        for o,x,y_,v_ in cars: o.location=(x,y_+v_*s,.06)
        for o,x,yy_,p,g in eb:
            ph=(p+s*.42)%1; o.location=(x+80*ph,yy_,150-170*ph); o.rotation_euler=(0,-.44,0); o.scale=[g]*3
        u=f/N[4]; sh=.004+.02*ss(50,132,f)
        look(cam,(1.5+math.sin(f*1.7)*sh*4,55+3*u,5.2+1.2*u+math.sin(f*2.3)*sh*4),(-1+math.sin(f*2.9)*sh*30,-40,15+7*ss(10,110,f)+math.sin(f*2.1)*sh*30),.02*math.sin(s))
    return upd

def shard(R,seed,m_out,m_in,ang=.42,depth=.45):
    """Kure kabugundan kopmus kita parcasi."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8,radius=1); o=bpy.context.object; me=o.data
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    F=np.empty(len(me.polygons)*3,np.int32); me.polygons.foreach_get('vertices',F); F=F.reshape(-1,3); bpy.data.objects.remove(o)
    c=np.array(ll(*seed)); d=np.arccos(np.clip(v@c,-1,1)); d=d+(fbm(v*4.5+11,5)-.47)*.55
    keep=(d<ang)[F].all(1); F=F[keep]; ids=np.unique(F); mp=-np.ones(len(v),int); mp[ids]=np.arange(len(ids)); F=mp[F]; P=v[ids]; n=len(P)
    E={}
    for q in F:
        for a,b in((q[0],q[1]),(q[1],q[2]),(q[2],q[0])):
            if (b,a) in E: del E[(b,a)]
            else: E[(a,b)]=1
    LY=9; V=[P*R]
    for k in range(1,LY+1):
        s=k/LY; sh=c*(P@c)[:,None]; rr=1-depth*s*(1-.55*(d[ids]/ang)[:,None].clip(0,1)**2)
        Q=(P+(sh-P)*(.55*s**1.4))*rr; Q=Q+((fbm(Q*13+3,4)-.47)[:,None]*c+(fbm(Q*9+30,4)-.47)[:,None]*(P-sh)*5)*.10*min(1,s*3); V.append(Q*R)
    fs=[tuple(q) for q in F]+[tuple(int(x)+LY*n for x in q[::-1]) for q in F]; nt=len(F)
    for k in range(LY):
        for a,b in E: fs.append((b+k*n,a+k*n,a+(k+1)*n,b+(k+1)*n))
    o=mesh('shard',np.concatenate(V),fs,m_out,True); o.data.materials.append(m_in)
    mi=np.ones(len(fs),np.int32); mi[:nt]=0; o.data.polygons.foreach_set('material_index',mi); o.data.update(); return o

def shot6(sc,cam):
    """Sessizlik: enkaz, sonen son isiklar."""
    stars_world(1.6); sd=Vector((.95,-.26,.42)).normalized(); sun(sd,6.5,(1,.86,.7)); sun((-.6,-.8,.5),.42,(.45,.6,1),.5)
    em,t=mat('surf'); d=earth_dir(t); day=tex(t,d,'earth-blue-marble.jpg'); ng=tex(t,d,'earth-night.jpg'); r=S(t,t.n('ShaderNodeSeparateColor',Color=ng).node.outputs[0],None)
    hsv=t.n('ShaderNodeHueSaturation',Saturation=.85,Value=.95,Color=day); p=t.tc('Object'); nz=t.noise(p,.9,6,.65); k=t.val('LIGHTS',1.); T_=t.val('TIME',0.)
    sc_=t.vm('MULTIPLY',p,(2.2,2.2,2.2)); rnd=t.n('ShaderNodeTexWhiteNoise',Vector=t.vm('FLOOR',sc_))
    alive=t.m('GREATER_THAN',rnd,T_)
    vo=t.n('ShaderNodeTexVoronoi',Vector=t.vm('MULTIPLY_ADD',t.noise(p,1.2,4,out=1),(1.2,1.2,1.2),p),Scale=.55,_props=dict(feature='DISTANCE_TO_EDGE'))
    bs=t.bsdf(Base_Color=t.mix(t.smooth(.46,.64,nz)*.6,hsv,(.018,.015,.013,1)),Roughness=.9,Normal=t.bump(nz,.7,.4))
    t.out(t.add(t.add(bs,t.emit((1,.66,.32,1),t.smooth(.04,.40,r)*alive*k*26.)),t.emit((1,.16,.02,1),t.smooth(.018,0.,vo)*t.smooth(.54,.66,nz)*3.5)))
    im,t=mat('inner'); p=t.tc('Object'); a=t.noise(p,.8,6,.66); b=t.noise(p,.35,5,.5,.6); dd=t.vm('LENGTH',p,out=1); dp=t.m('DIVIDE',dd,10.)
    hot=t.smooth(1.0,.55,dp+(b-.5)*.35); 
    t.out(t.add(t.bsdf(Base_Color=t.ramp(a,[(.3,(.03,.022,.018)),(.7,(.15,.10,.075))]),Roughness=1.,Normal=t.bump(a,.9,.7)),t.emit(t.ramp(hot,[(0,(.25,.01,0)),(.5,(1,.12,.01)),(1,(1,.42,.10))]),(hot**2.2)*t.smooth(.40,.64,a)*7.)))
    sh=shard(10,(22,42),em,im,.40,.42); c=ll(22,42)*9
    # parca yuzu kameraya baksin
    rm=rock_mat(True); setval(rm,'HEAT',5.); rc_=rock_mat(False); rng=np.random.default_rng(12); pr=[rock(f'r{i}',1.,rm if i==3 else rc_,40+i,5,6) for i in range(7)]; fl=[]
    for i in range(620):
        o=bpy.data.objects.new('d',pr[i%7].data); sc.collection.objects.link(o)
        an=rng.uniform(0,6.283); rad=34+rng.normal()*7; o.scale=[float(min(2.6,rng.pareto(1.6)*.14+.05))]*3
        pos=Vector((math.cos(an)*rad,math.sin(an)*rad*1.0,rng.normal()*2.6)); fl.append((o,pos,rng.uniform(-1,1,3),rng.uniform(-3,3,3)))
    for p_ in pr: p_.hide_render=True
    # soguyan cekirdek
    cm,t=mat('core'); p=t.tc('Object'); a=t.noise(p,.9,10,.68,.5); f_=t.m('ABSOLUTE',t.vm('DOT_PRODUCT',t.geo('Normal'),t.geo('Incoming'),out=1)); k=t.val('K',1.)
    t.out(t.add(t.bsdf(Base_Color=(.03,.02,.018,1),Roughness=1.,Normal=t.bump(a,.8,.5)),t.emit(t.ramp(a,[(.42,(.35,.02,0)),(.62,(1,.20,.02)),(.8,(1,.55,.16))]),t.smooth(.47,.72,a)*(f_*.8+.2)*10.*k))); core=rock('core',4.6,cm,77,7,4)
    tilt=Quaternion_((1,.25,0),.30); cam.data.lens=34
    import mathutils
    basis=mathutils.Matrix((Vector((1,0,0)),Vector((0,0,1)),Vector((0,-1,0)))).transposed()
    q_face=c.normalized().rotation_difference(Vector((-.62,-1,.42)).normalized())
    def upd(f):
        u=f/N[6]; s=f/FPS
        look(cam,(-6+5*u,-62-9*u,7+1.5*u),(2.5-.6*u,0,.6),-.06+.05*u)
        q=mathutils.Quaternion((.3,.2,1),-.16+.26*u)@mathutils.Quaternion((0,-1,0),.30)@q_face; sh.rotation_mode='QUATERNION'; sh.rotation_quaternion=q
        sh.location=Vector((-8.2+1.2*u,-34-1.5*u,3.4+.4*u))-q@c; core.location=(17,10,2.5); core.rotation_euler=(.3,.2,s*.05); setval(cm,'K',1.-.45*u)
        for o,p_,r_,e0 in fl:
            o.location=tilt@(mathutils.Matrix.Rotation(.05*u,3,'Z')@p_)+Vector((8,6,1)); o.rotation_euler=Vector(e0)+Vector(r_)*s*.35
        setval(em,'TIME',.25+.85*ss(16,118,f)); fk=1. if (f*7919%13)>2 else .45; setval(em,'LIGHTS',fk)
    return upd
def Quaternion_(ax,a):
    import mathutils; return mathutils.Quaternion(ax,a)

if __name__=='__main__':
    ap=argparse.ArgumentParser(); A=ap.add_argument
    A('--shot',type=int); A('--out'); A('--scale',type=float,default=1); A('--spp',type=int,default=24); A('--frames'); A('--save'); A('--step',type=int,default=1)
    a=ap.parse_args(); os.makedirs(a.out,exist_ok=True)
    sc,cam=reset(int(W*a.scale)//2*2,int(H*a.scale)//2*2,a.spp); upd=globals()[f'shot{a.shot}'](sc,cam)
    if a.save: upd(N[a.shot]//2); bpy.ops.wm.save_as_mainfile(filepath=a.save)
    import time
    for f in ([int(x) for x in a.frames.split(',')] if a.frames else range(0,N[a.shot],a.step)):
        p=os.path.join(a.out,f'{f:04d}.png')
        if not a.frames and os.path.exists(p): continue
        t0=time.time(); upd(f); sc.cycles.seed=f; sc.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print(f'S{a.shot} {f} {time.time()-t0:.1f}s',flush=True)
