"""Generate the original, animated GLB; Python 3 + numpy/scipy/trimesh/Pillow."""
import json, struct, io, math, random
from pathlib import Path
import numpy as np
import trimesh
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter
from PIL import Image
OUT=Path(__file__).resolve().parents[1]/'assets'/'christmas-coast.glb'
rng=random.Random(20261223)
G={'asset':{'version':'2.0','generator':'Vixtorlab procedural coastal diorama'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[],'animations':[]}
buf=bytearray(); cache={}; mats={}
def view(data,target=None):
    while len(buf)%4:buf.append(0)
    off=len(buf);buf.extend(data); v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
    if target:v['target']=target
    G['bufferViews'].append(v);return len(G['bufferViews'])-1
def acc(a,typ,target=None,bounds=False):
    a=np.asarray(a); a=a.astype('<u4' if a.dtype.kind in 'ui' else '<f4'); v=view(a.tobytes(),target)
    d={'bufferView':v,'componentType':5125 if a.dtype.kind=='u' else 5126,'count':len(a),'type':typ}
    if bounds:d.update(min=np.min(a,axis=0).reshape(-1).tolist(),max=np.max(a,axis=0).reshape(-1).tolist())
    G['accessors'].append(d);return len(G['accessors'])-1
def color(h):
    x=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]);return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).tolist()
def mat(name,h,rough=.8,alpha=1,emit=None,texture=None):
    if name in mats:return mats[name]
    p={'baseColorFactor':color(h)+[alpha],'metallicFactor':0,'roughnessFactor':rough}; d={'name':name,'pbrMetallicRoughness':p}
    if alpha<1:d.update(alphaMode='BLEND',doubleSided=True)
    if emit:d['emissiveFactor']=color(emit)
    if texture is not None:p['baseColorTexture']={'index':texture}
    G['materials'].append(d);mats[name]=len(G['materials'])-1;return mats[name]
# periodic procedural caustics texture, no external assets
N=384; yy,xx=np.mgrid[0:N,0:N]/N; nr=np.random.default_rng(32); seeds=nr.random((50,2)); d1=np.full((N,N),10.);d2=d1.copy()
for sx,sy in seeds:
    dx=np.abs(xx-sx);dy=np.abs(yy-sy);d=np.sqrt(np.minimum(dx,1-dx)**2+np.minimum(dy,1-dy)**2)
    d2=np.minimum(d2,np.maximum(d,d1));d1=np.minimum(d1,d)
edge=np.exp(-((d2-d1)/.008)**2); edge=gaussian_filter(edge,.8,mode='wrap'); wav=(np.sin(xx*math.tau*3+np.cos(yy*math.tau*2))+.5*np.cos(yy*math.tau*4))/3
rgb=np.clip(np.array([40,163,172])[None,None,:]+edge[...,None]*np.array([88,65,57])+wav[...,None]*np.array([14,22,22]),0,255).astype('uint8')
b=io.BytesIO();Image.fromarray(rgb).save(b,format='PNG');G['images']=[{'bufferView':view(b.getvalue()),'mimeType':'image/png','name':'Lagoon caustics'}];G['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}];G['textures']=[{'sampler':0,'source':0}]
sand=mat('Warm limestone sand','e7d9c3'); bed=mat('Lagoon seabed','79c8c3'); water=mat('Animated lagoon surface','ffffff',.22,.82,texture=0); glass=mat('Water cutaway','44b8bc',.23,.72); foam=mat('Sea foam','e1f4eb',.55,.82)
concrete=[mat('Tetrapod concrete '+str(i),c) for i,c in enumerate(['b8b7ae','c1c0b7','b0b2ab','c6c4ba'])]; wood=mat('Driftwood','a27e60'); darkwood=mat('Dark timber','745c48'); wall=mat('Cottage cream','e6d9c3'); roof=mat('Cottage roof','9e5e53'); trim=mat('Ivory trim','f0e9dc'); window=mat('Warm window','f9d68d',.4,1,'d79339'); red=mat('Muted Christmas red','bd5e50'); white=mat('Warm white','f5efe4'); gold=mat('Champagne gold','d9ac62',.35); green=[mat('Foliage '+str(i),c) for i,c in enumerate(['64876a','789470','8ba37a','52765f'])]; pine=[mat('Fir '+str(i),c) for i,c in enumerate(['466f5c','557d64','63896d'])]; skin=mat('Warm skin','e3b593'); shorts=mat('Linen shorts','e5d8bf'); teal=mat('Seafoam cloth','71abb0'); black=mat('Dark sandals','4c504b'); hair=mat('Hair','74563e'); pink=mat('Coral gift','d58773')
def mesh(name,vs,fs,m,uv=None,smooth=False):
    key=(name,m)
    if key in cache:return cache[key]
    v=np.array(vs,dtype=float);f=np.array(fs,dtype=int)
    if smooth:
        tm=trimesh.Trimesh(vertices=v,faces=f,process=False);norm=tm.vertex_normals.copy()
    else:
        tri=v[f];norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-9);v=tri.reshape(-1,3);norm=np.repeat(norm,3,axis=0)
        if uv is not None:uv=np.asarray(uv)[f].reshape(-1,2)
        f=np.arange(len(v)).reshape(-1,3)
    at={'POSITION':acc(v,'VEC3',34962,True),'NORMAL':acc(norm,'VEC3',34962)}
    if uv is not None:at['TEXCOORD_0']=acc(uv,'VEC2',34962)
    G['meshes'].append({'name':name,'primitives':[{'attributes':at,'indices':acc(f.ravel(),'SCALAR',34963),'material':m}]});cache[key]=len(G['meshes'])-1;return cache[key]
boxgeo=trimesh.creation.box(); sphgeo=trimesh.creation.icosphere(subdivisions=2,radius=1)
def primitive(kind,m):
    if (kind,m) in cache:return cache[(kind,m)]
    if kind=='box':return mesh(kind,boxgeo.vertices,boxgeo.faces,m)
    if kind=='sphere':return mesh(kind,sphgeo.vertices,sphgeo.faces,m,smooth=True)
    # tapered cylinder along local Y, height 1, lower radius 1, upper ratio
    ratio={'cylinder':1.,'taper':.62,'cone':.03,'frondbase':.38}[kind]; n=16; v=[]
    for y,r in [(-.5,1),(.5,ratio)]:
        for i in range(n):a=math.tau*i/n;v.append((r*math.cos(a),y,r*math.sin(a)))
    v.extend([(0,-.5,0),(0,.5,0)]);f=[]
    for i in range(n):j=(i+1)%n;f.extend([(i,i+n,j),(j,i+n,j+n),(2*n,i,j),(2*n+1,j+n,i+n)])
    return mesh(kind,v,f,m)
def node(name,p=(0,0,0),s=(1,1,1),q=None,parent=None,mi=None):
    d={'name':name,'translation':list(map(float,p)),'scale':list(map(float,s))}
    if q is not None:d['rotation']=list(map(float,q))
    if mi is not None:d['mesh']=mi
    G['nodes'].append(d);i=len(G['nodes'])-1
    if parent is None:G['scenes'][0]['nodes'].append(i)
    else:G['nodes'][parent].setdefault('children',[]).append(i)
    return i
def rot(x=0,y=0,z=0):return Rotation.from_euler('xyz',[x,y,z]).as_quat()
def obj(kind,m,p,s,parent=None,name=None,q=None):return node(name or kind,p,s,q,parent,primitive(kind,m))
def box(m,p,s,parent=None,name=None,q=None):return obj('box',m,p,s,parent,name,q)
def ball(m,p,s,parent=None,name=None,q=None):return obj('sphere',m,p,s,parent,name,q)
def rod(m,a,b,r,parent=None,kind='cylinder',name=None):
    a=np.asarray(a);b=np.asarray(b);d=b-a;l=np.linalg.norm(d);u=d/l;axis=np.cross([0,1,0],u);ang=math.acos(np.clip(u[1],-1,1));q=Rotation.from_rotvec(axis/np.linalg.norm(axis)*ang).as_quat() if np.linalg.norm(axis)>1e-7 else rot(0,0,math.pi if u[1]<0 else 0)
    return obj(kind,m,(a+b)/2,(r,l,r),parent,name,q)
root=node('Tropical Christmas Coast'); land=node('01 Sand and cutaway',parent=root); sea=node('02 Turquoise lagoon',parent=root); coast=node('03 Three-layer tetrapod revetment',parent=root); garden=node('04 Tropical landscape',parent=root); buildings=node('05 Christmas pavilion',parent=root); festive=node('06 Christmas tree and gifts',parent=root); furniture=node('07 Beach loungers and parasol',parent=root); people=node('08 Animated Christmas visitors',parent=root)
box(sand,(0,-.26,-3.0),(12,.88,6),land,'Sand cutaway');box(bed,(0,-.64,3),(12,.12,6),sea,'Visible shallow seabed')
# separate water faces, no overlapping opaque volume
v=[(-6,.025,0),(-6,.025,6),(6,.025,6),(6,.025,0)];mi=mesh('Water surface quad',v,[(0,1,2),(0,2,3)],water,[(0,0),(0,1.25),(2.5,1.25),(2.5,0)]);node('WaterSurface',parent=sea,mi=mi)
for name,vs in [('SeaFront',[(-6,-.58,6),(6,-.58,6),(6,.025,6),(-6,.025,6)]),('SeaLeft',[(-6,-.58,0),(-6,-.58,6),(-6,.025,6),(-6,.025,0)]),('SeaRight',[(6,-.58,6),(6,-.58,0),(6,.025,0),(6,.025,6)])]:node(name,parent=sea,mi=mesh(name,vs,[(0,1,2),(0,2,3)],glass))
# 3 irregularly interlocking rows of identical tetrapods; directions have dot product -1/3
D=np.array([[0,1,0],[2*math.sqrt(2)/3,-1/3,0],[-math.sqrt(2)/3,-1/3,math.sqrt(6)/3],[-math.sqrt(2)/3,-1/3,-math.sqrt(6)/3]])
for layer,(z,y,count) in enumerate([(0.19,.08,23),(-.15,.25,22),(-.48,.43,21)]):
    for i in range(count):
        x=-5.65+(i+.5*(layer%2))*11.1/(count-1)+rng.uniform(-.12,.12)
        if x>5.83:continue
        m=rng.choice(concrete);g=node(f'Tetrapod L{layer+1} {i+1:02}',(x,y+rng.uniform(-.055,.055),z+rng.uniform(-.11,.11)),q=rot(rng.uniform(-.85,.85),rng.uniform(0,math.tau),rng.uniform(-.85,.85)),parent=coast)
        ball(m,(0,0,0),(.15,.15,.15),g)
        for d in D:rod(m,d*.055,d*.34,.135,g,'taper')
# scattered wave foam threads close to shore; no blocks at outer corners
for j in range(3):
    for i in range(29):
        x=-5.85+i*.41+rng.uniform(-.08,.08);z=.52+j*.15+rng.uniform(-.075,.075)
        if rng.random()<.17:continue
        rod(foam,(x,.04,z),(min(5.96,x+rng.uniform(.13,.32)),.04,z+rng.uniform(-.07,.07)),.012,sea,name='Foam streak')
# palm foliage mesh, curved rib with pointed leaflet silhouette
for i,(x,z,h) in enumerate([(-4.7,-4.7,2.8),(-.2,-5.1,3.25),(4.85,-4.7,2.65),(5.1,-2.6,2.05)]):
    g=node('Coconut palm '+str(i+1),(x,.18,z),parent=garden);lean=rng.uniform(-.25,.25);prev=np.array([0,0,0.]);
    for j in range(12):
        t=(j+1)/12;end=np.array([lean*t*t,h*t,.18*t*t]);rod(wood,prev,end,.12-.055*t,g,'taper');prev=end
    top=prev
    for j in range(9):
        a=j*math.tau/9+rng.uniform(-.19,.19);L=rng.uniform(.92,1.4)*(h/2.8);w=L*.16;v=[];f=[]
        for k in range(13):
            t=k/12;rr=t*L;dy=.25*math.sin(math.pi*t)-.48*t*t;ww=w*math.sin(math.pi*t)**.65*(.64 if k%2 else 1)
            v.extend([(rr,dy,0),(rr-.05,dy-.04,ww),(rr-.05,dy-.04,-ww)])
        for k in range(12):
            a0=k*3;b0=a0+3;f.extend([(a0,b0,a0+1),(a0+1,b0,b0+1),(a0,a0+2,b0),(a0+2,b0+2,b0)])
        m=green[j%len(green)];G['materials'][m]['doubleSided']=True;node('Arching palm frond',top,q=rot(0,a,0),parent=g,mi=mesh(f'palm{i}-{j}',v,f,m))
    for j in range(3):ball(darkwood,top+np.array([.16*math.cos(j*2.1),-.16,.16*math.sin(j*2.1)]),(.11,.14,.11),g)
for i,(x,z) in enumerate([(-5.1,-2.9),(-3.8,-5.35),(1.2,-5.25),(4.95,-3.75),(4.75,-1.65),(-5.35,-5.55),(.2,-4.7),(3.9,-5.35)]):
    g=node('Coastal planting '+str(i+1),(x,.18,z),parent=garden)
    for j in range(8):
        a=j*math.tau/8+rng.uniform(-.2,.2);r=rng.uniform(.25,.42);p=(r*.65*math.cos(a),.13+rng.random()*.09,r*.65*math.sin(a));ball(green[j%4],p,(r,.065,.12),g,q=rot(0,-a,rng.uniform(.25,.65)))
# Cottage: front faces +Z, roof ridge along Z
h=node('Timber Christmas cottage',(2.55,.18,-3.85),parent=buildings)
box(darkwood,(0,.12,0),(2.4,.24,1.92),h);box(wall,(0,.94,0),(2.15,1.42,1.68),h)
# gable prism
v=[(-1.075,1.65,-.84),(1.075,1.65,-.84),(0,2.35,-.84),(-1.075,1.65,.84),(1.075,1.65,.84),(0,2.35,.84)];f=[(0,2,1),(3,4,5),(0,3,5),(0,5,2),(1,2,5),(1,5,4),(0,1,4),(0,4,3)];node('Gable',parent=h,mi=mesh('gable',v,f,wall))
for sign in [-1,1]:
    box(roof,(sign*.59,2.025,0),(1.46,.13,2.04),h,q=rot(0,0,-sign*.57));box(trim,(sign*.59,2.105,0),(1.45,.07,2.06),h,q=rot(0,0,-sign*.57))
    for j in range(9):
        z=-.96+j*.24;rod(roof,(0,2.42,z),(sign*1.22,1.63,z),.018,h)
for x in [-1.06,1.06]:
    for z in [-.84,.84]:box(wood,(x,.94,z),(.09,1.44,.09),h)
for k in range(8):
    y=.29+k*.17;box(wood,(0,y,.85),(2.1,.021,.018),h);box(wood,(1.08,y,0),(.018,.021,1.68),h);box(wood,(-1.08,y,0),(.018,.021,1.68),h)
box(darkwood,(0,.71,.885),(.47,.93,.06),h);box(window,(0,.84,.923),(.29,.51,.023),h);box(wood,(0,.84,.94),(.025,.52,.025),h);ball(gold,(.17,.58,.95),(.034,.034,.024),h)
for x in [-.72,.72]:
    box(darkwood,(x,1.02,.88),(.46,.55,.055),h);box(window,(x,1.02,.915),(.36,.45,.018),h);box(wood,(x,1.02,.93),(.026,.45,.025),h);box(wood,(x,1.02,.93),(.36,.026,.025),h)
for x in [-1,1]:
    for z in [-.45,.35]:
        box(darkwood,(x*1.09,1.01,z),(.05,.55,.48),h);box(window,(x*1.12,1.01,z),(.023,.44,.37),h);box(wood,(x*1.135,1.01,z),(.022,.44,.025),h)
box(wood,(.55,2.28,-.42),(.28,.65,.29),h);box(darkwood,(.55,2.62,-.42),(.34,.09,.35),h)
for i in range(3):box(wood,(0,.06+i*.075,1.2-i*.11),(.91,.13,.35),h)
for j in range(15):
    x=-1.12+j*.16;y=1.67+.64*(1-abs(x)/1.12);ball(window,(x,y,.98),(.039,.039,.039),h)
# wreath
for j in range(16):a=j*math.tau/16;ball(green[j%4],(.16*math.cos(a),1.83+.16*math.sin(a),.88),(.058,.058,.035),h)
ball(red,(0,1.7,.93),(.08,.045,.035),h)
# gifts

def gift(p,s,m,parent,angle=0,name='Wrapped gift'):
    g=node(name,p,q=rot(0,angle,0),parent=parent);box(m,(0,s*.48,0),(s,s*.96,s),g);box(gold,(0,s*.49,0),(s*.16,s,s*1.025),g);box(gold,(0,s*.49,0),(s*1.025,s,s*.16),g);ball(gold,(-s*.13,s*1.05,0),(s*.15,s*.065,s*.075),g,q=rot(0,0,-.35));ball(gold,(s*.13,s*1.05,0),(s*.15,s*.065,s*.075),g,q=rot(0,0,.35));return g
tr=node('Decorated Christmas fir',(-.65,.18,-3.45),parent=festive);rod(wood,(0,0,0),(0,1.95,0),.12,tr)
for i,(r,y,ht) in enumerate([(.81,.43,1.05),(.68,.79,.98),(.54,1.14,.88),(.41,1.49,.76),(.29,1.82,.68),(.17,2.06,.55)]):
    obj('cone',pine[i%3],(0,y+ht/2,0),(r,ht,r),tr)
    for j in range(11-i):
        a=j*math.tau/(11-i)+i*.77;rr=r*.82;ball([red,gold,white][(j+i)%3],(rr*math.cos(a),y+.15,rr*math.sin(a)),(.065,.065,.065),tr)
# star extruded as double sided triangles
v=[(0,2.76,0)];f=[]
for j in range(10):a=math.pi/2+j*math.pi/5;r=.22 if j%2==0 else .09;v.append((r*math.cos(a),2.76+r*math.sin(a),0))
for j in range(10):f.append((0,j+1,(j+1)%10+1))
G['materials'][gold]['doubleSided']=True;node('Golden star',parent=tr,mi=mesh('star',v,f,gold))
for i in range(9):a=i*math.tau/9;gift((.92*math.cos(a),0,.92*math.sin(a)),rng.uniform(.22,.35),[red,pink,teal][i%3],tr,rng.random())
for i in range(3):gift((3.9+i*.3,.18,-3),.23,[red,pink,teal][i],festive,i*.3)
# umbrella and two lounge chairs
u=node('Striped beach parasol',(-3.6,.18,-1.65),parent=furniture);rod(wood,(0,0,0),(0,1.55,0),.034,u)
for j in range(12):
    a=j*math.tau/12;b=(j+1)*math.tau/12;vs=[(0,1.68,0),(.69*math.cos(a),1.43,.69*math.sin(a)),(.69*math.cos(b),1.43,.69*math.sin(b)),(.71*math.cos(a),1.34,.71*math.sin(a)),(.71*math.cos(b),1.34,.71*math.sin(b))];m=teal if j%2 else white;G['materials'][m]['doubleSided']=True;node('Parasol canopy',parent=u,mi=mesh(f'canopy{j}',vs,[(0,2,1),(1,2,3),(2,4,3)],m));rod(wood,(0,1.64,0),vs[1],.009,u)
ball(wood,(0,1.7,0),(.045,.045,.045),u)
for j in range(2):
    g=node('Lounge chair',(-4.0+j*.66,.18,-1.32),q=rot(0,-.2,0),parent=furniture)
    for x in [-.23,.23]:
        rod(wood,(x,.08,-.54),(x,.08,.58),.035,g);rod(wood,(x,.09,-.44),(x,.3,-.35),.028,g);rod(wood,(x,.09,.43),(x,.25,.4),.028,g);rod(wood,(x,.28,-.1),(x,.62,-.53),.035,g)
    box(white,(0,.24,.22),(.43,.075,.72),g);box(white,(0,.44,-.32),(.43,.07,.58),g,q=rot(-.68,0,0));box(teal,(0,.285,.42),(.4,.025,.11),g)
# character rig; all limb transforms animate in local coordinates

def person(name,p,is_santa=False):
    g=node(name,p,parent=people);height=1 if is_santa else .77;G['nodes'][g]['scale']=[height]*3
    shirt=red if is_santa else teal;legmat=shorts if is_santa else pink
    ball(shirt,(0,.53,0),(.19,.25,.15),g);box(legmat,(0,.33,0),(.28,.20,.23),g)
    if is_santa:
        for j in range(6):a=j*math.tau/6;ball(white,(.16*math.cos(a),.57,.135*math.sin(a)),(.036,.026,.035),g)
    ball(skin,(0,.82,0),(.135,.15,.12),g);ball(skin,(0,.82,.12),(.037,.035,.032),g)
    for x in [-.046,.046]:ball(black,(x,.855,.108),(.016,.015,.015),g)
    if is_santa:
        ball(white,(0,.755,.09),(.13,.105,.08),g);ball(white,(0,.79,.14),(.10,.034,.037),g);ball(white,(0,.925,0),(.15,.037,.145),g);obj('cone',red,(0,.995,0),(.13,.18,.13),g,q=rot(0,0,-.35));ball(white,(.064,1.085,0),(.044,.044,.044),g)
    else:
        ball(hair,(0,.86,-.037),(.136,.117,.105),g);obj('cylinder',shorts,(0,.937,0),(.15,.033,.15),g);ball(shorts,(0,.959,0),(.108,.053,.108),g)
    legs=[];arms=[]
    for sign in [-1,1]:
        l=node('Leg '+str(sign),(sign*.085,.32,0),parent=g);legs.append(l);rod(skin,(0,0,0),(0,-.245,0),.047,l);ball(black,(0,-.28,.028),(.062,.037,.087),l)
        a=node('Arm '+str(sign),(sign*.18,.65,0),parent=g);arms.append(a);rod(shirt,(0,0,0),(sign*.047,-.105,.015),.055,a);rod(skin,(sign*.047,-.105,.015),(sign*.035,-.15,.17),.04,a);ball(skin,(sign*.035,-.15,.17),(.044,.045,.044),a)
    return g,legs,arms
santa,sl,sa=person('Santa — summer outfit',(1.35,.18,-1.65),True); child,cl,ca=person('Gift recipient',(2.25,.18,-1.35));
G['nodes'][santa]['rotation']=rot(0,math.pi/2,0).tolist();G['nodes'][child]['rotation']=rot(0,-math.pi/2,0).tolist();held=gift((0,.46,.25),.23,red,santa,name='Gift in Santa’s hands'); delivered=gift((2.00,.18,-1.35),.23,red,people,name='Delivered present');G['nodes'][delivered]['scale']=[0,0,0]
# glTF animation clip with continuous loop and visible transfer
an={'name':'Christmas gift delivery','channels':[],'samplers':[]};
def track(n,path,t,values,interp='LINEAR'):
    ia=acc(np.array(t,dtype=float),'SCALAR',bounds=True);oa=acc(np.array(values,dtype=float),'VEC4' if path=='rotation' else 'VEC3');idx=len(an['samplers']);an['samplers'].append({'input':ia,'output':oa,'interpolation':interp});an['channels'].append({'sampler':idx,'target':{'node':n,'path':path}})
T=[0,1,2,3,4,5,6,7,8,9,10,11,12];X=[.35,.65,.95,1.25,1.45,1.48,1.48,1.2,.9,.6,.35,.35,.35]
track(santa,'translation',T,[(x,.18+(.025 if i in [1,3,7,9] else 0),-1.35) for i,x in enumerate(X)]);track(santa,'rotation',[0,5.8,6.6,7,10,11,12],[rot(0,a,0) for a in [math.pi/2,math.pi/2,math.pi/2,3*math.pi/2,3*math.pi/2,math.pi/2,math.pi/2]])
for i,l in enumerate(sl):
    tt=np.arange(0,12.01,.25);track(l,'rotation',tt,[rot((-.32 if i else .32)*math.sin(t*math.tau*1.5) if t<4.5 or 7<t<10 else 0,0,0) for t in tt])
for i,a in enumerate(sa):track(a,'rotation',[0,4,5,6,7,11,12],[rot(x,0,0) for x in [0,0,-.55,-.55,0,0,0]])
for i,a in enumerate(ca):track(a,'rotation',[0,3.5,5,6.5,8,12],[rot(x,0,0) for x in [0,0,-.7,-.7,0,0]])
track(held,'scale',[0,5.35,5.4,11.9,12],[(1,1,1),(1,1,1),(0,0,0),(0,0,0),(1,1,1)],'STEP');track(delivered,'scale',[0,5.4,10.8,12],[(0,0,0),(1,1,1),(0,0,0),(0,0,0)],'STEP');G['animations'].append(an)
# GLB write
while len(buf)%4:buf.append(0)
G['buffers']=[{'byteLength':len(buf)}];j=json.dumps(G,separators=(',',':'),ensure_ascii=True).encode();j+=b' '*((-len(j))%4);out=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\x00')+buf;OUT.write_bytes(out);print(f'{OUT}: {len(out):,} bytes, {len(G["nodes"])} nodes, {len(G["meshes"])} meshes, {len(an["channels"])} animation channels')
