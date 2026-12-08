import os, numpy as np, trimesh
from trimesh.visual.material import PBRMaterial
scene=trimesh.Scene()
black=PBRMaterial(name="Obsidian scales",baseColorFactor=[18,20,25,255],metallicFactor=.82,roughnessFactor=.28)
red=PBRMaterial(name="Crimson wing membranes",baseColorFactor=[105,12,18,255],metallicFactor=.35,roughnessFactor=.42,emissiveFactor=[.35,.015,.005])
ember=PBRMaterial(name="Molten ember",baseColorFactor=[255,70,12,255],metallicFactor=.15,roughnessFactor=.25,emissiveFactor=[.9,.08,.01])
iron=PBRMaterial(name="Dark iron",baseColorFactor=[35,27,29,255],metallicFactor=.9,roughnessFactor=.25)
def add(m,n,mat):
 m.visual=trimesh.visual.TextureVisuals(material=mat); scene.add_geometry(m,node_name=n,geom_name=n)
def ball(n,c,r,mat=black):
 m=trimesh.creation.icosphere(subdivisions=2); m.apply_scale(r); m.apply_translation(c); add(m,n,mat)
def link(n,a,b,r,mat=black,tip=False):
 a=np.array(a,float); b=np.array(b,float); d=b-a
 m=(trimesh.creation.cone(radius=r,height=np.linalg.norm(d),sections=12) if tip else trimesh.creation.cylinder(radius=r,height=np.linalg.norm(d),sections=12))
 m.apply_transform(trimesh.geometry.align_vectors([0,0,1],d)); m.apply_translation((a+b)/2); add(m,n,mat)
def wing(side):
 # Broad swept wing with a gently arched 3D membrane.
 root=np.array([.06*side,.48,.055])
 tips=np.array([
  [.38,.91,.02],[.92,1.18,.015],[1.28,1.08,.01],
  [1.12,.76,.005],[1.30,.57,-.005],[1.02,.38,-.005],
  [1.10,.10,-.01],[.73,.19,.005],[.40,-.02,.02]
 ],dtype=float)
 tips[:,0]*=side
 verts=[root.tolist()]
 faces=[]
 for j,p in enumerate(tips):
  mid=(root+p)/2
  mid[2]+=.085+(.025 if j%2==0 else 0)
  mid[0]+=.025*side
  idx=len(verts)
  verts.extend([mid.tolist(),p.tolist()])
  faces.append([0,idx,idx+1])
 membrane=trimesh.Trimesh(vertices=np.array(verts),faces=np.array(faces),process=False)
 add(membrane,f"Curved crimson wing membrane {side}",red)
 for j,k in enumerate([1,3,5,7,8]):
  end=tips[k]
  link(f"Raised wing spar {side}-{j}",root,end,.027 if j<3 else .020,iron)
  ball(f"Wing joint {side}-{j}",end+np.array([0,0,.025]),(.035,.035,.025),ember if j==0 else iron)
 link(f"Fire vein {side}",[.34*side,.65,.14],[1.08*side,1.02,.10],.012,ember)

# Armored upright dragon, front toward camera
ball("Torso",(0,-.05,0),(.29,.48,.25)); ball("Chest armor",(0,-.22,.19),(.22,.34,.13),iron); ball("Shoulders",(0,.36,0),(.30,.22,.22))
link("Neck",(0,.30,0),(0,.82,.02),.14); ball("Head",(0,.91,.03),(.22,.20,.19)); ball("Muzzle",(0,.82,.22),(.16,.10,.16)); ball("Jaw",(0,.75,.18),(.14,.055,.13))
for s in [-1,1]:
 link(f"Horn {s}",[s*.12,1,0],[s*.26,1.30,-.015],.075,black,True)
 link(f"Cheek horn {s}",[s*.16,.82,.04],[s*.28,.73,.02],.045,black,True)
 ball(f"Eye socket {s}",(s*.105,.93,.185),(.055,.042,.026)); ball(f"Eye glow {s}",(s*.105,.93,.208),(.027,.020,.012),ember)
wing(-1); wing(1)
for s in [-1,1]:
 sh=[s*.24,.34,.02]; el=[s*.39,.04,.16]; wr=[s*.50,-.12,.24]
 link(f"Arm upper {s}",sh,el,.085); ball(f"Elbow {s}",el,(.09,.09,.09)); link(f"Arm lower {s}",el,wr,.065); ball(f"Palm {s}",wr,(.075,.07,.07))
 for k in range(3):
  x=s*(.49+k*.035); link(f"Finger claw {s}-{k}",[x,-.15,.25],[x+s*.025,-.23,.29],.022,ember,True)
 hip=[s*.18,-.34,0]; knee=[s*.23,-.62,.08]; ankle=[s*.20,-.82,.13]
 ball(f"Hip {s}",hip,(.15,.17,.15)); link(f"Thigh {s}",hip,knee,.105); ball(f"Knee {s}",knee,(.11,.10,.12)); link(f"Shin {s}",knee,ankle,.075); ball(f"Foot {s}",(s*.22,-.86,.24),(.12,.07,.16))
 for k in range(3):
  x=s*.22+(k-1)*.065; link(f"Toe talon {s}-{k}",[x,-.87,.31],[x,-.96,.38],.028,ember,True)
tail=[(0,-.38,-.04),(.08,-.58,-.06),(.17,-.76,-.07),(.28,-.91,-.08),(.39,-1.02,-.08)]
for i in range(len(tail)-1): link(f"Tail {i}",tail[i],tail[i+1],.10-i*.016)
for i,p in enumerate(tail[1:]): ball(f"Tail armor {i}",p,(.075-i*.009,.09-i*.01,.07-i*.008))
link("Tail blade",tail[-1],(.54,-1.12,-.08),.09,black,True)
for i,y in enumerate([.70,.48,.25,.02,-.22,-.43]): link(f"Back spike {i}",(0,y,.17 if y<.3 else .12),(0,y+.10,(.17 if y<.3 else .12)+.13),.055,black,True)
ball("Heart of fire",(0,-.05,.265),(.055,.10,.018),ember)
center=(scene.bounds[0]+scene.bounds[1])/2
for g in scene.geometry.values(): g.apply_translation(-center)
os.makedirs("source/app/src/main/assets/models",exist_ok=True)
out="source/app/src/main/assets/models/dragon.glb"; scene.export(out)
assert os.path.getsize(out)>20000
print(f"Original NEXUS dragon: {os.path.getsize(out)} bytes, {len(scene.geometry)} meshes")
