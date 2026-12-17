"""M.E.S.H. MD-01 concept mesh, Y up, +Z road-facing, metres.
Requires numpy and trimesh. Generates an editable named-part GLB and offline viewer.
"""
from pathlib import Path
import json, math
import numpy as np
import trimesh as tm

OUT=Path(__file__).resolve().parent
scene=tm.Scene()
parts=[]
WHITE='#f3f4f1'; GRAY='#c9d0d3'; BLUE='#167aa9'; ORANGE='#f28b29'; BLACK='#202b33'; GLASS='#244f64'; STEEL='#65747e'; DARK='#17232d'
TILT=math.radians(12)
T=tm.transformations.rotation_matrix(TILT,[1,0,0],point=[0,0,.04])

def part(name,mesh,color,tilt=True,metal=0.,rough=.7):
    if tilt: mesh.apply_transform(T)
    mesh.fix_normals()
    rgba=[int(color[i:i+2],16) for i in (1,3,5)]+[255]
    mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(name=name,baseColorFactor=rgba,metallicFactor=metal,roughnessFactor=rough))
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0,name
    scene.add_geometry(mesh,geom_name=name,node_name=name)
    parts.append((name,mesh,color))

def box(n,c,e,col,tilt=True,metal=0):
    m=tm.creation.box(e);m.apply_translation(c);part(n,m,col,tilt,metal)

def chamfer(n,c,w,h,d,r,col,tilt=True):
    x=w/2;y=h/2;z=d/2
    xy=[(-x+r,-y),(x-r,-y),(x,-y+r),(x,y-r),(x-r,y),(-x+r,y),(-x,y-r),(-x,-y+r)]
    v=np.array([(a,b,k) for k in [-z,z] for a,b in xy])+c
    f=[]
    for i in range(1,7):f.extend([(0,i+1,i),(8,8+i,8+i+1)])
    for i in range(8):j=(i+1)%8;f.extend([(i,j,j+8),(i,j+8,i+8)])
    part(n,tm.Trimesh(v,f,process=False),col,tilt)

def cyl(n,c,r,d,col,tilt=True,axis=(0,0,1),segments=16,metal=0.,rough=.7):
    m=tm.creation.cylinder(radius=r,height=d,sections=segments);m.apply_transform(tm.geometry.align_vectors([0,0,1],axis));m.apply_translation(c);part(n,m,col,tilt,metal,rough)

# Rear mounting hardware is stationary while enclosure faces road at 12 degrees down.
chamfer('pole_adapter_plate',[0,0,-.048],.15,.22,.022,.012,STEEL,False)
for sign in [-1,1]:
    y=sign*.076
    # Curved saddle is expressed as a shallow chamfered clamp block.
    chamfer(f'clamp_saddle_{sign}',[0,y,-.071],.15,.042,.032,.006,STEEL,False)
    for x in [-.055,.055]:cyl(f'clamp_bolt_{sign}_{x}',[x,y,-.09],.009,.012,GRAY,False,segments=6,metal=.65)
chamfer('mount_arm',[0,0,-.004],.095,.095,.09,.01,STEEL,False)
cyl('tilt_pivot',[0,0,.04],.038,.138,STEEL,False,axis=(1,0,0),metal=.4)
for x in [-.074,.074]:cyl(f'pivot_cap_{x}',[x,0,.04],.018,.01,GRAY,False,axis=(1,0,0),segments=12,metal=.6)
# Enclosure (nominal 320 x 240 x 170 mm, excluding mount and lips).
chamfer('rear_shell',[0,0,.103],.32,.24,.126,.018,WHITE)
chamfer('cover_seam',[0,0,.169],.319,.239,.008,.018,GRAY)
chamfer('front_cover',[0,0,.191],.32,.24,.036,.018,WHITE)
chamfer('sensor_recess',[0,-.029,.211],.248,.112,.010,.012,BLACK)
# One illustrative optical aperture; adjacent bay is a blank modular cover, not a second claimed sensor.
cyl('camera_bezel',[-.068,-.027,.219],.041,.012,DARK,segments=24)
cyl('camera_trim',[-.068,-.027,.226],.034,.004,BLUE,segments=24)
cyl('camera_glass',[-.068,-.027,.229],.029,.004,GLASS,segments=24,rough=.23)
cyl('camera_optic',[-.068,-.027,.232],.015,.003,DARK,segments=20,rough=.16)
chamfer('expansion_blank',[.063,-.029,.219],.080,.074,.007,.010,'#35424a')
# Compact rain lip and recessed seams, not a long CCTV-style visor.
chamfer('rain_lip',[0,.044,.222],.266,.016,.044,.006,WHITE)
box('orange_lower_trim',[0,-.102,.211],[.246,.014,.005],ORANGE)
box('blue_left_trim',[-.143,-.012,.211],[.012,.134,.005],BLUE)
for x in [-.129,.129]:
    for y in [-.089,.089]:cyl(f'cover_screw_{x}_{y}',[x,y,.211],.0036,.003,STEEL,segments=8,metal=.55)
# Neutral inactive indicator and protected cable gland at underside.
cyl('status_indicator',[.109,.079,.211],.0045,.003,'#66808b',segments=12)
cyl('cable_gland',[.074,-.128,.085],.012,.018,STEEL,axis=(0,1,0),segments=12)
cyl('gland_seal',[.074,-.142,.085],.008,.012,DARK,axis=(0,1,0),segments=12)
# Actual 3D letter strokes, readable on the front face; not a texture dependency.
glyphs={'M':[(0,0,0,1),(0,1,.5,.45),(.5,.45,1,1),(1,1,1,0)],'E':[(0,0,0,1),(0,1,1,1),(0,.5,.77,.5),(0,0,1,0)],'S':[(1,1,0,1),(0,1,0,.5),(0,.5,1,.5),(1,.5,1,0),(1,0,0,0)],'H':[(0,0,0,1),(1,0,1,1),(0,.5,1,.5)]}
for i,ch in enumerate('MESH'):
    for j,(x1,y1,x2,y2) in enumerate(glyphs[ch]):
        a=np.array([-.075+i*.037+x1*.022,.068+y1*.026,.212]);b=np.array([-.075+i*.037+x2*.022,.068+y2*.026,.212]);v=b-a
        m=tm.creation.box([np.linalg.norm(v)+.003,.0033,.002]);m.apply_transform(tm.transformations.rotation_matrix(math.atan2(v[1],v[0]),[0,0,1]));m.apply_translation((a+b)/2);part(f'brand_{ch}_{j}',m,BLUE)
    if i<3: box(f'brand_dot_{i}',[-.045+i*.037,.069,.212],[.0035,.0035,.002],BLUE)

# Validate GLB round trip and export actual triangles for identical offline preview.
p=OUT/'MD-01.glb';p.write_bytes(scene.export(file_type='glb'))
re=tm.load(p,force='scene');assert len(re.geometry)==len(parts)
assert np.allclose(re.bounds,scene.bounds,atol=1e-6)
tri_count=sum(len(m.faces) for _,m,_ in parts)
assert tri_count==sum(len(m.faces) for m in re.geometry.values())
data=[]
for name,m,col in parts:
    rgb=[int(col[i:i+2],16)/255 for i in (1,3,5)]
    for verts,normal in zip(m.triangles,m.face_normals):
        for v in verts:data.extend([*v,*normal,*rgb])
# round to sufficient precision for a model measured in metres
(OUT/'mesh-data.json').write_text(json.dumps([round(float(x),6) for x in data],separators=(',',':')))
print(json.dumps({'parts':len(parts),'triangles':tri_count,'bounds_m':scene.bounds.tolist(),'glb_bytes':p.stat().st_size}))

# Recreate the standalone exact-mesh browser preview when the template is present.
template=OUT/'viewer_template.html'
if template.exists():
    (OUT/'MD-01-preview.html').write_text(template.read_text().replace('__MESH_DATA__',(OUT/'mesh-data.json').read_text()))
