"""M.E.S.H. HU-01 design candidate, metres, +Y up, +Z forward.
Generate a rigged (rigid segmented) GLB with a looping walk animation.
Only presentation geometry; no pedestrian movement/control logic.
"""
import json, math, struct
from pathlib import Path
import numpy as np
import trimesh as tm

OUT=Path(__file__).resolve().parent
MATS={'skin':'#b98261','hair':'#302922','shirt':'#526f86','pants':'#343e4b','shoe':'#24282e','sole':'#777a7c','eye':'#29231f','collar':'#415b70'}
# rings are [y, x radius, z radius, z centre]; all vertices in local coordinates.
PARTS=[]; BONES={}
def bone(name,parent,xyz): BONES[name]=(parent,xyz)
def ring(name,b,xyz,rings,mat,n=10): PARTS.append(dict(name=name,bone=b,xyz=xyz,rings=rings,mat=mat,n=n))
bone('root',None,[0,0,0]);bone('pelvis','root',[0,.91,0]);bone('torso','pelvis',[0,.10,0]);bone('head','torso',[0,.50,0]);
ring('hips','pelvis',[0,0,0],[[-.10,.125,.084,0],[0,.166,.098,0],[.10,.153,.091,0]],'pants',12)
ring('shirt','torso',[0,0,0],[[0,.15,.092,0],[.10,.145,.085,0],[.25,.178,.105,0],[.37,.207,.092,0],[.43,.123,.078,0],[.45,.078,.066,0]],'shirt',12)
ring('neck','head',[0,0,0],[[-.075,.055,.05,0],[.02,.051,.046,0]],'skin',10)
ring('face','head',[0,0,0],[[0,.038,.039,.012],[.036,.070,.066,.008],[.105,.087,.078,0],[.17,.081,.075,-.004],[.215,.055,.05,-.009],[.23,.018,.02,-.009]],'skin',12)
ring('hair','head',[0,0,0],[[.145,.085,.078,-.005],[.191,.083,.077,-.005],[.225,.062,.052,-.009],[.243,.023,.022,-.009]],'hair',12)
ring('nose','head',[0,.075,.071],[[0,.016,.009,.005],[.022,.012,.014,.01],[.038,.008,.004,0]],'skin',8)
for k,sg in [('L',-1),('R',1)]:
 ring('ear_'+k,'head',[sg*.086,.087,-.001],[[-.024,.012,.013,0],[0,.017,.018,0],[.028,.010,.013,0]],'skin',8)
 ring('eye_'+k,'head',[sg*.035,.112,.071],[[-.004,.010,.004,0],[.005,.010,.004,0]],'eye',8)
 bone('upper_arm_'+k,'torso',[sg*.19,.345,0]);bone('forearm_'+k,'upper_arm_'+k,[sg*.023,-.275,0]);bone('hand_'+k,'forearm_'+k,[0,-.238,0]);
 ring('sleeve_'+k,'upper_arm_'+k,[0,0,0],[[-.155,.059,.060,0],[-.07,.069,.067,0],[.046,.059,.054,0]],'shirt',10)
 ring('upper_skin_'+k,'upper_arm_'+k,[sg*.018,0,0],[[-.282,.046,.047,0],[-.145,.052,.053,0]],'skin',10)
 ring('forearm_'+k,'forearm_'+k,[0,0,0],[[-.238,.031,.029,0],[-.115,.044,.043,0],[.018,.046,.045,0]],'skin',10)
 ring('hand_'+k,'hand_'+k,[0,0,0],[[-.105,.027,.019,.007],[-.065,.039,.025,.005],[-.012,.033,.023,0],[.006,.029,.025,0]],'skin',10)
 bone('thigh_'+k,'pelvis',[sg*.092,-.035,0]);bone('shin_'+k,'thigh_'+k,[0,-.415,0]);bone('foot_'+k,'shin_'+k,[0,-.365,0]);
 ring('trouser_thigh_'+k,'thigh_'+k,[0,0,0],[[-.43,.058,.061,0],[-.22,.079,.078,0],[.035,.083,.084,0]],'pants',10)
 ring('trouser_shin_'+k,'shin_'+k,[0,0,0],[[-.365,.043,.044,0],[-.17,.06,.061,-.008],[.018,.059,.060,0]],'pants',10)
 ring('shoe_'+k,'foot_'+k,[0,0,0],[[-.081,.055,.116,.049],[-.046,.058,.12,.049],[-.009,.048,.088,.021],[.014,.046,.051,0]],'shoe',10)
 ring('sole_'+k,'foot_'+k,[0,0,0],[[-.095,.057,.119,.049],[-.079,.057,.119,.049]],'sole',10)
# animation is a rigid-joint walk, not skinned deformation.
def angles(t):
 a={};s=math.sin(2*math.pi*t); c=math.cos(2*math.pi*t)
 for k,sg in [('L',-1),('R',1)]:
  v=s*sg
  a['thigh_'+k]=-.48*v;a['shin_'+k]=.75*max(0,v);a['foot_'+k]=-.20*max(0,v)
  a['upper_arm_'+k]=.36*v;a['forearm_'+k]=-.17-.16*max(0,v)
 return a

def geom(p):
 n=p['n'];v=[]
 for y,rx,rz,zc in p['rings']:
  for i in range(n):
   a=2*math.pi*i/n;v.append([rx*math.cos(a),y,zc+rz*math.sin(a)])
 f=[];r=len(p['rings'])
 for j in range(r-1):
  for i in range(n):
   k=(i+1)%n;a=j*n+i;b=j*n+k;c=(j+1)*n+k;d=(j+1)*n+i;f.extend([[a,c,b],[a,d,c]])
 for i in range(1,n-1):f.extend([[0,i,i+1],[(r-1)*n,(r-1)*n+i+1,(r-1)*n+i]])
 m=tm.Trimesh(vertices=v,faces=f,process=False);m.fix_normals();assert m.is_watertight and m.is_winding_consistent and m.volume>0
 m.apply_translation(p['xyz']);return m

def build():
 # Write glTF directly so the joint hierarchy and walk animation are retained.
 data=bytearray(); views=[]; acc=[]; meshes=[]; nodes=[]; materials=[]
 def accessor(a,typ,ct,target=None):
  a=np.ascontiguousarray(a);offset=len(data);data.extend(a.tobytes());data.extend(b'\0'*((-len(data))%4));vi=len(views);views.append(dict(buffer=0,byteOffset=offset,byteLength=a.nbytes,**({'target':target} if target else {})));i=len(acc);item=dict(bufferView=vi,componentType=ct,count=len(a),type=typ);item['min']=np.min(a,axis=0).reshape(-1).tolist();item['max']=np.max(a,axis=0).reshape(-1).tolist();acc.append(item);return i
 for name,col in MATS.items():
  rgb=[int(col[i:i+2],16)/255 for i in (1,3,5)];rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb];materials.append(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=rgb+[1],metallicFactor=0,roughnessFactor=.86)))
 ids={}
 for n,(parent,pos) in BONES.items():
  ids[n]=len(nodes);nodes.append(dict(name=n,translation=pos,children=[]));
  if parent:nodes[ids[parent]]['children'].append(ids[n])
 triangles=0
 for p in PARTS:
  m=geom(p);triangles+=len(m.faces);v=m.vertices[m.faces].reshape(-1,3).astype('<f4');normal=np.repeat(m.face_normals,3,axis=0).astype('<f4');i=len(meshes);meshes.append(dict(name=p['name'],primitives=[dict(attributes=dict(POSITION=accessor(v,'VEC3',5126,34962),NORMAL=accessor(normal,'VEC3',5126,34962)),material=list(MATS).index(p['mat']),mode=4)]));nodes[ids[p['bone']]]['children'].append(len(nodes));nodes.append(dict(name=p['name'],mesh=i))
 ts=np.linspace(0,1.08,33,dtype='<f4');ti=accessor(ts,'SCALAR',5126);samplers=[];channels=[]
 for n in angles(0):
  q=np.array([[math.sin(angles(float(t)/1.08)[n]/2),0,0,math.cos(angles(float(t)/1.08)[n]/2)] for t in ts],dtype='<f4');i=len(samplers);samplers.append(dict(input=ti,output=accessor(q,'VEC4',5126),interpolation='LINEAR'));channels.append(dict(sampler=i,target=dict(node=ids[n],path='rotation')))
 # Align the lowest shoe vertex to ground at each sampled pose. Horizontal translation stays simulator-owned.
 def ground_y(phase):
  a=angles(phase); world={}
  for n,(parent,p) in BONES.items():
   A=a.get(n,0);c=math.cos(A);s=math.sin(A);T=np.array([[1,0,0,p[0]],[0,c,-s,p[1]],[0,s,c,p[2]],[0,0,0,1]])
   world[n]=world[parent]@T if parent else T
  return min(tm.transform_points(geom(p).vertices,world[p['bone']])[:,1].min() for p in PARTS if p['mat'] in ('shoe','sole'))
 pos=np.array([[0,.91-ground_y(float(t)/1.08),0] for t in ts],dtype='<f4');i=len(samplers);samplers.append(dict(input=ti,output=accessor(pos,'VEC3',5126),interpolation='LINEAR'));channels.append(dict(sampler=i,target=dict(node=ids['pelvis'],path='translation')))
 j=dict(asset=dict(version='2.0',generator='M.E.S.H. HU-01'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,meshes=meshes,materials=materials,buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=acc,animations=[dict(name='walk_in_place',samplers=samplers,channels=channels)])
 for n in nodes:
  if n.get('children')==[]:n.pop('children')
 js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(data))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data
 p=OUT/'HU-01.glb';p.write_bytes(glb);s=tm.load(p,force='scene');print('parts',len(PARTS),'triangles',triangles,'bounds',s.bounds.tolist(),'joints',len(BONES),'animation channels',len(channels));assert len(s.geometry)==len(PARTS) and np.isfinite(s.bounds).all() and abs(s.bounds[0,1])<1e-6
 (OUT/'geometry.json').write_text(json.dumps(dict(parts=PARTS,bones=BONES,materials=MATS),separators=(',',':')))
if __name__=='__main__':build()
