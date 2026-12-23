// Plan 3 (çarpma) ve Plan 5 (parçalanma). ?shot=3|5 ile tarayıcıda canlı izlenir; render.js kare kare yakalar.
import * as THREE from 'three';
const Q=new URLSearchParams(location.search), SHOT=+(Q.get('shot')||3), W=+(Q.get('w')||1920), H=+(Q.get('h')||804);
const LEN={3:144,5:156};
const D=Math.PI/180, ll=(lo,la)=>new THREE.Vector3(Math.cos(la*D)*Math.cos(lo*D),Math.cos(la*D)*Math.sin(lo*D),Math.sin(la*D));
const SUN=ll(-75,14), HIT=ll(-31,19), R=10;
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(W,H); renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=SHOT===3?.72:.62; document.body.append(renderer.domElement);
const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(32,W/H,.1,2000); cam.up.set(0,0,1);
const load=async(n,srgb=true)=>{const t=await new THREE.TextureLoader().loadAsync('/assets/'+n);t.wrapS=THREE.RepeatWrapping;t.anisotropy=8;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t};
const [day,night,clouds,stars]=await Promise.all([load('earth-blue-marble.jpg'),load('earth-night.jpg'),load('clouds.jpg',false),load('stars.jpg')]);
const U={t:{value:0},day:{value:day},night:{value:night},clouds:{value:clouds},stars:{value:stars},sun:{value:SUN},hit:{value:HIT}};

const LIB=`
uniform float t; uniform sampler2D day,night,clouds,stars; uniform vec3 sun,hit;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,r=0.;for(int i=0;i<5;i++){r+=a*vn(p);p=p*2.03+7.1;a*=.5;}return r;}
vec2 eq(vec3 d){return vec2(atan(d.y,d.x)/6.2831853+.5,asin(clamp(d.z,-1.,1.))/3.14159265+.5);}
vec3 fire(float x){x=clamp(x,0.,1.6);return vec3(1.,.20,.022)*pow(x,2.1)*1.15+vec3(1.,.62,.25)*pow(max(x-.62,0.),2.)*3.4;}
vec3 earthLit(vec3 d,vec3 V,float cl){ vec2 u=eq(d); vec3 c=texture2D(day,u).rgb; float nd=dot(d,sun);
 float water=1.-smoothstep(.02,.12,c.b-c.r*1.15)*1.; water=smoothstep(.02,.12,c.b-c.r*1.15);
 vec3 b=mix(c*1.5,vec3(.004,.018,.055),water); float df=max(nd,0.);
 b=mix(vec3(dot(b,vec3(.3,.6,.1))),b,.82); vec3 o=b*df*2.2; o+=water*vec3(1.,.9,.75)*pow(max(dot(d,normalize(sun+V)),0.),90.)*.9*df;
 o+=vec3(1.,.62,.28)*smoothstep(.04,.45,texture2D(night,u).r)*smoothstep(.10,-.12,nd)*5.*(1.-cl);
 return mix(o,vec3(.92,.94,.97)*(df*2.5+.004),cl*.95);}
float inside(float f){return exp(-(f-.2)*9.);}`;
const END=`gl_FragColor=vec4(col,al);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n`;
const VERT=`varying vec3 vP,vN,vW;void main(){vP=position;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const VAR=`varying vec3 vP,vN,vW;`;
const mk=(frag,o={},vert=VERT)=>new THREE.ShaderMaterial({uniforms:U,vertexShader:vert,fragmentShader:LIB+frag,...o});
const add=(g,m)=>{const o=new THREE.Mesh(g,m);o.frustumCulled=false;scene.add(o);return o};
const ADD={transparent:true,depthWrite:false,blending:THREE.AdditiveBlending};
scene.add(new THREE.Mesh(new THREE.SphereGeometry(900,48,24),mk(VAR+`void main(){vec3 col=texture2D(stars,eq(normalize(vP))).rgb*.9;float al=1.;${END}}`,{side:THREE.BackSide,depthWrite:false})));
// yerel teğet çatı
const e1=new THREE.Vector3(0,0,1).cross(HIT).normalize(), e2=HIT.clone().cross(e1).normalize();
let seed=11; const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}, rn=()=>Math.sqrt(-2*Math.log(rnd()+1e-9))*Math.cos(6.2832*rnd());
let update;

function atmosphere(extra){
 add(new THREE.SphereGeometry(R*1.025,192,96),mk(VAR+`void main(){vec3 V=normalize(cameraPosition-vW);float f=dot(vN,V);
 float a=f<.219?pow(max(f,0.)/.219,2.4):exp(-(f-.219)*7.); float s=dot(vN,sun),l=smoothstep(-.12,.40,s);
 vec3 c=mix(mix(vec3(.8,.25,.10),vec3(.6,.38,.36),smoothstep(0.,.14,l)),vec3(.17,.44,1.),smoothstep(.1,.35,l)); vec3 col=c*a*l*1.25; float al=1.; ${extra} ${END}}`,ADD));}

if(SHOT===3){
 // --- Dünya + şok dalgası
 add(new THREE.SphereGeometry(R,256,128),mk(VAR+`void main(){vec3 d=normalize(vP),V=normalize(cameraPosition-vW);
 float a=acos(clamp(dot(d,hit),-1.,1.)); float n=fbm(d*5.),n2=fbm(d*16.+n*2.); float r=.02+.27*pow(t,.82)+(n-.5)*.05;
 float cl=texture2D(clouds,eq(d)).r; cl*=smoothstep(r-.01,r+.10,a);
 vec3 col=earthLit(d,V,cl);
 float beh=smoothstep(r,r-.04,a); 
 float ringW=.012+.012*t; float ring=exp(-pow((a-r)/ringW,2.)), ring2=exp(-pow((a-r-.05-.02*t)/.02,2.));
 vec3 burnt=mix(vec3(.02,.012,.01),vec3(.09,.05,.035),n2)*(max(dot(d,sun),0.)*1.6+.05);
 col=mix(col,burnt,beh*(.72+.25*smoothstep(.5,.35,n)));
 float heat=beh*exp(-(r-a)*(3.1-.22*t))*smoothstep(.30,.72,n2+.22*exp(-a*4.));
 float fil=pow(1.-abs(2.*fbm(d*11.+vec3(0.,0.,t*.15))-.95),9.)*beh; 
 col+=fire(heat*1.25+fil*.55*exp(-a*1.0));
 col+=fire(1.5*exp(-t*.07))*smoothstep(.17+.02*t,.0,a+(n2-.5)*.12)*(.25+n2*1.1);
 col+=vec3(1.,.58,.26)*ring*(2.6*exp(-t*.25))*(.35+n2)+vec3(.8,.9,1.)*ring2*.55*exp(-t*.3)*max(dot(d,sun)+.25,0.);
 float al=1.; ${END}}`));
 atmosphere(`float g=acos(clamp(dot(vN,hit),-1.,1.)),r=.02+.27*pow(t,.82);col+=vec3(1.,.42,.14)*exp(-pow((g-r)/.06,2.))*a*1.0*exp(-t*.2)+vec3(1.,.28,.08)*a*smoothstep(r,0.,g)*.7;`);
 // --- ejekta tacı: eğri, yırtık perde
 for(let k=0;k<3;k++){
  const g=new THREE.PlaneGeometry(1,1,220,50); const m=mk(`varying vec2 vU;varying float vK;uniform float k;void main(){float n=fbm(vec3(cos(vU.x*6.2832)*4.,sin(vU.x*6.2832)*4.,vU.y*1.6-t*.35+k*9.)*1.3),s=fbm(vec3(cos(vU.x*6.2832)*22.,sin(vU.x*6.2832)*22.,vU.y*2.2-t*.6+k*5.));
   float e=smoothstep(0.,.30,vU.y)*smoothstep(1.,.25,vU.y+(n-.5)*1.1); float a=e*smoothstep(.30,.72,s*.65+n*.42); float cool=exp(-t*.23)*(1.25-vU.y*.85);
   vec3 col=fire(a*cool*1.35)*a*.9; float al=1.; ${END}}`,{...ADD,side:THREE.DoubleSide,uniforms:{...U,k:{value:k},E1:{value:e1},E2:{value:e2}}},
   LIB+`uniform float k;uniform vec3 E1,E2;varying vec2 vU;void main(){vU=uv;float th=uv.x*6.2831853,v=uv.y; vec3 rd=E1*cos(th)+E2*sin(th);
   float g=1.-exp(-t*(.55-.08*k)); float w=.75+.5*vn(vec3(cos(th)*3.,sin(th)*3.,k*7.)); float ang=(.035+.13*pow(t,.6)*(1.+k*.35))+v*v*g*.42*w*(1.+k*.4);
   float hgt=g*(3.6-.7*k)*w*(v*(1.9-v)); vec3 dir=normalize(hit*cos(ang)+rd*sin(ang)); gl_Position=projectionMatrix*viewMatrix*vec4(dir*(${R}.+hgt),1.);}`);
  add(g,m);
 }
 // --- ateş topu
 add(new THREE.IcosahedronGeometry(1,48),mk(`varying vec3 vP,vN,vW;varying float vD;void main(){vec3 V=normalize(cameraPosition-vW);float f=abs(dot(normalize(vP),V));float n=fbm(vP*4.+vec3(0.,0.,-t*.7));
  vec3 col=fire((1.5*exp(-t*.24))*(.35+n*1.1)*(.4+.7*f))*1.1; float al=smoothstep(.12,.55,f)*smoothstep(5.6,2.6,t); ${END}}`,{transparent:true,depthWrite:false},
  LIB+`varying vec3 vP,vN,vW;varying float vD;void main(){vP=position;float g=1.-exp(-t*1.1);float n=fbm(position*2.3+vec3(0.,0.,t*.25));vec3 p=position*(.25+1.45*g)*(.62+.8*n);vec3 w=hit*(${R}.+.35*g)+p;vW=w;vN=position;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`));
 // --- balistik kıvılcımlar
 {const n=26000,v=new Float32Array(n*3),q=new Float32Array(n*2);for(let i=0;i<n;i++){const th=rnd()*6.2832,el=.35+.95*Math.pow(rnd(),.7),clump=.75+.5*Math.sin(th*7+2)*Math.sin(th*3);const sp=(1.2+4.6*Math.pow(rnd(),2.2))*clump;
  const d=new THREE.Vector3().addScaledVector(e1,Math.cos(th)*Math.cos(el)).addScaledVector(e2,Math.sin(th)*Math.cos(el)).addScaledVector(HIT,Math.sin(el)).multiplyScalar(sp);v.set([d.x,d.y,d.z],i*3);q.set([rnd(),rnd()],i*2);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(v,3));g.setAttribute('q',new THREE.BufferAttribute(q,2));
 const p=new THREE.Points(g,mk(`varying float vA;varying float vQ;void main(){float r=length(gl_PointCoord-.5)*2.;vec3 col=fire(vA*(.7+vQ*.6))*smoothstep(1.,.1,r);float al=1.;${END}}`,ADD,
 `uniform float t;uniform vec3 hit;attribute vec2 q;varying float vA,vQ;void main(){float T=max(t-q.x*.25,0.);vec3 w=hit*${R}.+position*T*exp(-T*.05);w-=normalize(w)*.24*T*T;float al=length(w)-${R}.;vA=(al>0.?1.:0.)*exp(-t*.20)*1.1;vQ=q.y;
  vec4 m=viewMatrix*vec4(w,1.);gl_Position=projectionMatrix*m;gl_PointSize=(.014+.045*q.y*q.y*q.y)*${H}./-m.z*3.2;}`));p.frustumCulled=false;scene.add(p);}
 const cd=ll(-13,-24), side=cd.clone().cross(new THREE.Vector3(0,0,1)).normalize(), up=side.clone().cross(cd).normalize();
 update=f=>{const s=f/24,u=f/LEN[3];U.t.value=.02+s*1.02; const dist=25+6.5*u, sh=.10*Math.exp(-s*.9);
  cam.position.copy(cd).multiplyScalar(dist).addScaledVector(side,-1.5+1.5*u).addScaledVector(up,1.2);
  cam.lookAt(new THREE.Vector3().addScaledVector(side,-1.7+1.2*u+sh*Math.sin(f*2.1)).addScaledVector(up,6.4-3.2*u+sh*Math.cos(f*2.9))); };
}else{
 // --- gezegeni gürültülü Voronoi parçalarına böl
 const P8=new Float32Array(4096).map(()=>rnd()), hh=(x,y,z)=>P8[((x&15)|((y&15)<<4)|((z&15)<<8))], L=(a,b,t)=>a+(b-a)*t;
 const vn=(x,y,z)=>{const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z);let a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
  return L(L(L(hh(i,j,k),hh(i+1,j,k),a),L(hh(i,j+1,k),hh(i+1,j+1,k),a),b),L(L(hh(i,j,k+1),hh(i+1,j,k+1),a),L(hh(i,j+1,k+1),hh(i+1,j+1,k+1),a),b),c)};
 const fb=(x,y,z)=>vn(x,y,z)*.55+vn(x*2.1+5,y*2.1,z*2.1)*.28+vn(x*4.3,y*4.3+9,z*4.3)*.17;
 const NC=74, C=[]; for(let i=0;i<NC;i++){const z=1-2*(i+.5)/NC,a=i*2.39996+rn()*.35,q=Math.sqrt(1-z*z);C.push(new THREE.Vector3(q*Math.cos(a)+rn()*.1,q*Math.sin(a)+rn()*.1,z+rn()*.1).normalize());}
 const cell=(x,y,z)=>{const w=.42,X=x+w*(fb(x*3+3,y*3,z*3)-.5),Y=y+w*(fb(x*3,y*3+31,z*3)-.5),Z=z+w*(fb(x*3,y*3,z*3+57)-.5);let b=-9,b2=-9,bi=0;for(let i=0;i<NC;i++){const c=C[i],d=c.x*X+c.y*Y+c.z*Z;if(d>b){b2=b;b=d;bi=i}else if(d>b2)b2=d}return[bi,b-b2]};
 const ico=new THREE.IcosahedronGeometry(1,150).attributes.position.array, nf=ico.length/9;
 const pos=[],ctr=[],inf=[],rdm=[]; const RC=C.map(()=>[rn(),rn(),rn(),rnd()]);
 const push=(p,c,dep,edge)=>{pos.push(p[0],p[1],p[2]);const k=C[c];ctr.push(k.x,k.y,k.z);inf.push(dep,edge);rdm.push(...RC[c])};
 const key=(p)=>Math.round(p[0]*2e4)+','+Math.round(p[1]*2e4)+','+Math.round(p[2]*2e4), edges=new Map(), dc=new Map();
 const bd=p=>{const k=key(p);let v=dc.get(k);if(v===undefined){v=cell(...p)[1];dc.set(k,v)}return v};
 const faces=[];
 for(let i=0;i<nf;i++){const v=[0,1,2].map(j=>[ico[i*9+j*3],ico[i*9+j*3+1],ico[i*9+j*3+2]]);const m=[0,1,2].map(j=>(v[0][j]+v[1][j]+v[2][j])/3);const c=cell(...m)[0];
  for(const p of v)push(p,c,0,bd(p));
  for(let j=0;j<3;j++){const a=v[j],b=v[(j+1)%3],ka=key(a),kb=key(b),o=edges.get(kb+'|'+ka);if(o!==undefined){if(o[0]!==c){faces.push([a,b,c],[o[1],o[2],o[0]])}edges.delete(kb+'|'+ka)}else edges.set(ka+'|'+kb,[c,a,b]);}}
 // yan duvarlar + iç yüz
 const LY=7, inn=(p,c,k)=>{const s=k/LY,K=C[c],d=p[0]*K.x+p[1]*K.y+p[2]*K.z,w=.40*Math.pow(s,1.3)+(fb(p[0]*5+s*5,p[1]*5,p[2]*5+c*3)-.5)*.75*Math.min(1,s*2.2),r=1-s*.46;const n=(fb(p[0]*6+s*4,p[1]*6+c,p[2]*6)-.5)*.22*Math.min(1,s*3);return[0,1,2].map(j=>{const kk=[K.x,K.y,K.z][j]*d;return (p[j]+(kk-p[j])*w)*(r+n)})};
 for(const[a,b,c]of faces){for(let k=0;k<LY;k++){const A=inn(a,c,k),B=inn(b,c,k),A2=inn(a,c,k+1),B2=inn(b,c,k+1),d=k/LY+.01,d2=(k+1)/LY;push(A,c,d,0);push(A2,c,d2,0);push(B,c,d,0);push(B,c,d,0);push(A2,c,d2,0);push(B2,c,d2,0);}
  const A=inn(a,c,LY),B=inn(b,c,LY),K=C[c];push(A,c,1,0);push([K.x*.40,K.y*.40,K.z*.40],c,1,0);push(B,c,1,0);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('ctr',new THREE.Float32BufferAttribute(ctr,3));g.setAttribute('inf',new THREE.Float32BufferAttribute(inf,2));g.setAttribute('rdm',new THREE.Float32BufferAttribute(rdm,4));
 Object.assign(U,{ex:{value:0}});
 const MOVE=`uniform float ex;mat3 rot(vec3 a,float g){a=normalize(a);float s=sin(g),c=cos(g),o=1.-c;return mat3(o*a.x*a.x+c,o*a.x*a.y+a.z*s,o*a.z*a.x-a.y*s,o*a.x*a.y-a.z*s,o*a.y*a.y+c,o*a.y*a.z+a.x*s,o*a.z*a.x+a.y*s,o*a.y*a.z-a.x*s,o*a.z*a.z+c);}`;
 add(g,mk(`varying vec3 vP,vW,vC;varying vec2 vI;varying mat3 vM;uniform float ex;void main(){vec3 d=normalize(vP),V=normalize(cameraPosition-vW);vec3 N=vM*d; float a=acos(clamp(dot(d,hit),-1.,1.));
  float n=fbm(d*6.),n2=fbm(vP*17.+n); vec3 col; float al=1.;
  if(vI.x<.005){ vec2 u=eq(d); vec3 c=texture2D(day,u).rgb; vec3 b=mix(c*.75,vec3(.035,.025,.02),smoothstep(.30,.60,n2*.6+n*.5)); 
   vec3 nn=normalize(N+(vec3(vn(vP*38.),vn(vP*38.+9.),vn(vP*38.+21.))-.5)*.75); col=b*(max(dot(nn,sun),0.)*2.5+.012);
   float w=smoothstep(.0,1.,(t*1.25+.35-a)*2.2+(n-.5)); float e=vI.y;
   float cr=smoothstep(.030*w,0.,e)*w, hal=exp(-e*26.)*w; float fil=pow(1.-abs(2.*fbm(d*9.)-.95),16.)*w;
   float cool=1.-.62*smoothstep(.5,6.,ex); col+=fire(cr*1.15*cool+(hal*.42*(.1+n2*1.4)+fil*.8)*cool); col+=fire(1.05*cool*(.2+n2*1.3))*smoothstep(.30,.05,a+(n2-.5)*.22);
   float sm=smoothstep(.45,.72,fbm(d*3.4+vec3(t*.05)))*smoothstep(.6,0.,ex); col=mix(col,vec3(.055,.04,.035)*(max(dot(N,sun),0.)*2.2+.03),sm*.75);
  }else{ float dd=vI.x; vec3 X0=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(X0,V)<0.)X0=-X0; vec3 c0=normalize(vC),tg=normalize(d-c0*dot(d,c0)+1e-4); vec3 nz=vec3(fbm(vP*9.),fbm(vP*9.+13.),fbm(vP*9.+29.))-.48; vec3 X=normalize(vM*normalize(tg*(1.-dd*.8)-c0*dd*1.1+nz*3.2)+X0*.35); float strata=vn(vec3(dd*26.+n*6.,0.,3.));
   vec3 b=mix(vec3(.035,.025,.02),vec3(.17,.105,.075),strata*n2*1.7); vec3 cw=normalize(-vW); col=b*(max(dot(X,sun),0.)*1.7+.02)+b*vec3(1.,.4,.12)*max(dot(X,cw),0.)*9./(1.+ex*.35);
   float ht=smoothstep(.10,.95,dd+(n2-.5)*.55)*exp(-ex*.09); col+=fire(ht*1.25*(.35+n2*1.1)); col+=fire(1.1*(.5+n2))*smoothstep(1.6,0.,ex); }
  ${END}}`,{side:THREE.DoubleSide},MOVE+`attribute vec3 ctr;attribute vec2 inf;attribute vec4 rdm;varying vec3 vP,vW,vC;varying vec2 vI;varying mat3 vM;uniform vec3 hit;
  void main(){vP=position;vC=ctr;vI=inf;vec3 pv=ctr*.74;float sp=.55+.9*rdm.w+.65*max(dot(ctr,hit),0.);vM=rot(rdm.xyz+.01,ex*.16*(rdm.w-.35)*1.7);vec3 w=(vM*(position-pv)+pv)*${R}.+normalize(ctr+rdm.xyz*.16)*ex*sp*1.15;vW=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`));
 // çekirdek
 add(new THREE.IcosahedronGeometry(1,40),mk(VAR+`uniform float ex;void main(){vec3 V=normalize(cameraPosition-vW);float f=max(dot(normalize(vP),V),0.);float n=fbm(vP*3.5+t*.25);vec3 col=fire((.55+n*1.1)*(.45+.75*f)*mix(1.35,.95,smoothstep(0.,12.,ex)))*1.2;float al=1.;${END}}`,{},
  LIB+`varying vec3 vP,vN,vW;void main(){vP=position;vN=position;vec3 w=position*4.3*(.82+.36*fbm(position*2.6+t*.12));vW=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`));
 // çekirdek parıltısı (billboard)
 const glow=add(new THREE.PlaneGeometry(2,2),mk(`varying vec2 q;uniform float ex;void main(){float r=length(q);float k=smoothstep(0.,1.2,ex)*exp(-ex*.055);vec3 col=vec3(1.,.36,.10)*(pow(max(1.-r,0.),3.)*.42)*k+vec3(1.,.7,.4)*exp(-r*r*30.)*k*.35;float al=1.;${END}}`,{...ADD,depthTest:false},`varying vec2 q;void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position*30.,1.);}`));
 // enkaz tanecikleri
 {const n=42000,v=new Float32Array(n*3),q=new Float32Array(n*2);for(let i=0;i<n;i++){const d=new THREE.Vector3(rn(),rn(),rn()).normalize();const c=.6+.8*fb(d.x*4+9,d.y*4,d.z*4);d.multiplyScalar((.5+2.6*Math.pow(rnd(),1.8))*c);v.set([d.x,d.y,d.z],i*3);q.set([rnd(),rnd()],i*2)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(v,3));g.setAttribute('q',new THREE.BufferAttribute(q,2));
 const p=new THREE.Points(g,mk(`varying float vA,vQ,vL;void main(){float r=length(gl_PointCoord-.5)*2.;vec3 col=mix(vec3(.20,.15,.12)*vL,fire(vA*(.5+vQ*.8)),step(.12,vQ));float al=smoothstep(1.,.5,r)*step(.001,vA);${END}}`,{transparent:true,depthWrite:false},
 `uniform float ex,t;uniform vec3 sun;attribute vec2 q;varying float vA,vQ,vL;void main(){vec3 w=normalize(position)*(6.+3.6*q.x)+position*ex*1.35;vA=ex>.02?exp(-ex*.075)*1.2:0.;vQ=q.y;vL=.6;vec4 m=viewMatrix*vec4(w,1.);gl_Position=ex>.02?projectionMatrix*m:vec4(9.,9.,9.,1.);gl_PointSize=(.03+.13*pow(q.x*q.y,3.))*${H}./-m.z*3.2;}`));p.frustumCulled=false;scene.add(p);}
 const atm=ex=>ex; atmosphere(`col=(col*vec3(.8,.35,.2)*.8+vec3(1.,.25,.05)*a*.35*smoothstep(0.,1.5,t))*(1.-smoothstep(1.7,2.3,t));`);
 const cd=ll(-14,14), side=cd.clone().cross(new THREE.Vector3(0,0,1)).normalize(), up=side.clone().cross(cd).normalize();
 update=f=>{const s=f/24,u=f/LEN[5],T=Math.max(0,s-2.15);U.t.value=s;
  U.ex.value=.10*ss(1.2,2.15,s)+ (T>0? 7.4*(1-Math.exp(-T*.62))+.55*T : 0);
  const d=31-2.2*ss(0,2.2,s)+21*(1-Math.exp(-T*.55)), sh=.05+.16*ss(.6,2.1,s)*(T>0?Math.exp(-T*1.3):1), a=-.16+.30*u;
  cam.position.copy(cd).multiplyScalar(Math.cos(a)*d).addScaledVector(side,Math.sin(a)*d).addScaledVector(up,3+2*u);
  cam.lookAt(new THREE.Vector3().addScaledVector(side,sh*Math.sin(f*2.3)).addScaledVector(up,sh*Math.sin(f*3.1+1))); glow.quaternion.copy(cam.quaternion);};
}
window.LEN=LEN[SHOT]; window.renderFrame=f=>{update(f);cam.updateMatrixWorld();renderer.render(scene,cam);};
window.renderFrame(0);
if(!Q.has('cap')){const t0=performance.now();(function loop(){window.renderFrame(((performance.now()-t0)/1000*24)%window.LEN);requestAnimationFrame(loop)})();}
window.READY=true;
