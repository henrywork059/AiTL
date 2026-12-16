"""TL-01-R1 standalone GLB generator; visual asset only."""
import argparse
from pathlib import Path
import math
import numpy as np
import trimesh as t

M={
 'pole':('#777e80',0), 'base':('#626a6d',0),'housing':('#252a2c',0),'border':('#c8c9c3',0),'board':('#191d20',0),'rim':('#101416',0),'red_off':('#421d22',0),'amber_off':('#4c3519',0),'green_off':('#163d2e',0),'red_on':('#ff373f',1),'amber_on':('#ffb326',1),'green_on':('#28ed83',1),'yellow':('#e5b62c',0),'button':('#454b4b',0)}
def rgba(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))+(255,)
def part(s,name,mesh,mat):
 c,em=M[mat]; col=rgba(c)
 mesh.visual=t.visual.TextureVisuals(material=t.visual.material.PBRMaterial(name=mat,baseColorFactor=col,metallicFactor=.25 if mat in ('pole','base') else 0,roughnessFactor=.72,emissiveFactor=np.array(col[:3])/255*.8 if em else [0,0,0]))
 s.add_geometry(mesh,node_name=name,geom_name=name)
 return mesh
def box(s,n,xyz,ext,mat):
 m=t.creation.box(extents=ext);m.apply_translation(xyz);return part(s,n,m,mat)
def cyl(s,n,xyz,r,h,mat,axis=(0,1,0),sections=16):
 m=t.creation.cylinder(radius=r,height=h,sections=sections);m.apply_transform(t.geometry.align_vectors([0,0,1],axis));m.apply_translation(xyz);return part(s,n,m,mat)
def hood(s,n,x,y,z,r,depth):
 a=np.linspace(-math.pi/12,math.pi+math.pi/12,13);v=[]
 for radius,front in [(r,False),(r+.018,False),(r,True),(r+.018,True)]:
  for q in a:v.append((x+radius*math.cos(q),y+radius*math.sin(q),z+(depth*(.58+.42*max(0,math.sin(q))) if front else 0)))
 f=[];N=len(a)
 for i in range(N-1):
  for A,B in [(0,2),(1,3),(0,1),(2,3)]:
   p=A*N+i;q=B*N+i;f.extend([(p,p+1,q+1),(p,q+1,q)])
 for i in (0,N-1):f.extend([(i,N+i,3*N+i),(i,3*N+i,2*N+i)])
 m=t.Trimesh(vertices=v,faces=f,process=True);m.fix_normals();part(s,n,m,'housing')
def pole(s,h):
 cyl(s,'pole',(0,h/2,0),.065,h,'pole');cyl(s,'base_collar',(0,.075,0),.09,.15,'base');cyl(s,'cap',(0,h+.015,0),.067,.03,'pole')
def segment(s,n,p,q,r,mat):
 p=np.array(p);q=np.array(q);d=q-p;cyl(s,n,(p+q)/2,r,np.linalg.norm(d),mat,d/np.linalg.norm(d),8)
def person(s,prefix,y,z,walking,mat):
 def xy(x,dy):return (x,y+dy,z)
 cyl(s,prefix+'_head',xy(0,.089),.024,.009,mat,(0,0,1),12)
 seg=[((0,.051),(0,-.025)),((0,.04),(-.048,-.004)),((0,.04),(.048,-.004)),((0,-.019),(-.029,-.092)),((0,-.019),(.029,-.092))] if not walking else [((.012,.052),(-.012,-.023)),((.008,.038),(-.05,.002)),((.008,.038),(.059,.012)),((-.012,-.023),(.041,-.095)),((-.012,-.023),(-.069,-.076))]
 for i,(a,b) in enumerate(seg):segment(s,prefix+'_stroke_'+str(i),xy(*a),xy(*b),.012,mat)
def vehicle():
 s=t.Scene();pole(s,3.45);y=2.94
 box(s,'mount_upper',(0,3.31,.135),(.13,.10,.22),'base');box(s,'mount_lower',(0,2.56,.135),(.13,.10,.22),'base')
 box(s,'backboard_border',(0,y,.226),(.46,1.12,.035),'border');box(s,'backboard',(0,y,.25),(.425,1.085,.035),'board');box(s,'head_housing',(0,y,.34),(.31,.99,.155),'housing')
 for name,dy,on in [('red',.315,True),('amber',0,False),('green',-.315,False)]:
  cy=y+dy;cyl(s,name+'_bezel',(0,cy,.427),.127,.035,'rim',(0,0,1));cyl(s,'aspect_'+name,(0,cy,.449),.103,.018,name+('_on' if on else '_off'),(0,0,1));hood(s,name+'_visor',0,cy,.445,.121,.15)
 return s
def pedestrian():
 s=t.Scene();pole(s,2.80);y=2.39
 box(s,'mount_upper',(0,2.69,.128),(.13,.09,.20),'base');box(s,'mount_lower',(0,2.10,.128),(.13,.09,.20),'base');box(s,'head_housing',(0,y,.275),(.37,.74,.19),'housing')
 for name,dy,on,walk in [('red',.181,False,False),('green',-.181,True,True)]:
  cy=y+dy;cyl(s,name+'_bezel',(0,cy,.378),.165,.025,'rim',(0,0,1));cyl(s,name+'_dark_lens',(0,cy,.395),.145,.014,name+'_off',(0,0,1));person(s,'aspect_'+name,cy,.409,walk,name+('_on' if on else '_off'));hood(s,name+'_visor',0,cy,.394,.163,.145)
 box(s,'tactile_case',(0,1.08,.102),(.145,.22,.13),'yellow');box(s,'tactile_face',(0,1.10,.173),(.107,.12,.018),'button');cyl(s,'request_button',(0,1.07,.188),.031,.012,'yellow',(0,0,1));return s
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--output-dir',type=Path,required=True)
 args=parser.parse_args()
 args.output_dir.mkdir(parents=True,exist_ok=True)
 for s,n in [(vehicle(),'vehicle_signal'),(pedestrian(),'pedestrian_signal')]:
  assert all(m.is_watertight and m.is_winding_consistent for m in s.geometry.values())
  p=args.output_dir/(n+'.glb')
  p.write_bytes(s.export(file_type='glb'))
  r=t.load(p,force='scene')
  assert len(r.geometry)==len(s.geometry)
  assert np.isfinite(r.bounds).all() and abs(r.bounds[0,1])<1e-6
  print(n,len(r.geometry),sum(len(m.faces) for m in r.geometry.values()),r.bounds.tolist())
if __name__=='__main__':main()
