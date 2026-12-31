# ANC fuel station background (original 3D scene). Usage: python3 scene.py out.png samples scale%
import bpy,sys,math,random
from mathutils import Vector
random.seed(4)
out,spp,pc=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def mat(n,c,r=.5,m=0,e=0):
    M=bpy.data.materials.new(n);M.use_nodes=True;b=next(x for x in M.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    return M
G=mat('green',(.004,.2,.06),.3,0,1.1);W=mat('white',(1,1,1),.4,0,3.2);R=mat('red',(.8,.01,.01),.3,0,2.2)
WP=mat('paint',(.75,.78,.76),.35);GP=mat('gpaint',(.01,.22,.08),.25);RP=mat('rpaint',(.6,.015,.015),.25)
K=mat('black',(.012,.014,.013),.3);ST=mat('steel',(.55,.57,.57),.28,1);CE=mat('ceil',(.6,.64,.62),.5)
CON=mat('conc',(.22,.23,.22),.8);LED=mat('led',(1,.95,.85),.4,0,28);SCR=mat('scr',(.75,1,.85),.3,0,3);WARM=mat('warm',(1,.72,.38),.5,0,2.2)
Y=mat('yel',(.95,.6,.02),.5);WALL=mat('wall',(.16,.19,.17),.7)
def box(x,y,z,sx,sy,sz,m,bv=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bv:
        q=o.modifiers.new('b','BEVEL');q.width=bv;q.segments=4
    o.data.materials.append(m);return o
def cyl(x,y,z,r,h,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),rotation=rot,vertices=40);o=bpy.context.object;o.data.materials.append(m)
    bpy.ops.object.shade_smooth_by_angle();return o
def area(x,y,z,s,p,c,rot=(0,0,0)):
    l=bpy.data.lights.new('a','AREA');l.energy=p;l.size=s;l.color=c;o=bpy.data.objects.new('a',l);o.location=(x,y,z);o.rotation_euler=rot;S.collection.objects.link(o)
# wet asphalt
bpy.ops.mesh.primitive_plane_add(size=160,location=(0,20,0));g=bpy.context.object
M=mat('road',(.018,.021,.02),.3);nt=M.node_tree;b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
tc=nt.nodes.new('ShaderNodeTexCoord')
def noise(sc,d):
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;nt.links.new(tc.outputs['Object'],n.inputs['Vector']);return n
n1=noise(.35,4);cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.42;cr.color_ramp.elements[0].color=(.05,)*3+(1,);cr.color_ramp.elements[1].position=.62;cr.color_ramp.elements[1].color=(.38,)*3+(1,)
nt.links.new(n1.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],b.inputs['Roughness'])
n2=noise(45,6);bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.12;bp.inputs['Distance'].default_value=.02
nt.links.new(n2.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal']);g.data.materials.append(M)
# canopy
X,Y0,Y1=6.6,0,9;zc=5.1
box(0,4.5,zc+.55,2*X-.1,8.9,1,CE)
for sx,sy,px,py in[(2*X+.1,.12,0,Y0),(2*X+.1,.12,0,Y1),(.12,9.1,-X,4.5),(.12,9.1,X,4.5)]:
    box(px,py,zc+.62,sx,sy,.86,G);k=.03
    box(px,py,zc+.13,sx+k,sy+k,.1,W);box(px,py,zc+1.1,sx+k,sy+k,.07,R)
for i in range(4):
    for j in range(3):
        x=-4.8+i*3.2;y=1.6+j*2.9
        box(x,y,zc+.03,.75,.75,.04,LED,.01);area(x,y,zc-.03,.8,95,(1,.96,.88))
# columns
for x in(-4,4):
    for y in(2.4,6.8):
        box(x,y,2.55,.42,.42,5.1,WP,.04);box(x,y,.75,.46,.46,1.1,GP,.04)
# islands + pumps
def pump(x,y):
    box(x,y,.98,1.0,.56,1.55,WP,.06);box(x,y,.45,1.03,.59,.5,GP,.05);box(x,y,2.0,1.12,.64,.52,GP,.07)
    box(x,y-.31,2.0,.9,.04,.3,W,.02);box(x,y-.29,1.42,.66,.04,.4,K,.03);box(x,y-.315,1.46,.54,.02,.2,SCR,.01)
    box(x,y-.3,.72,1.03,.03,.05,R)
    for s in(-1,1):
        box(x+s*.57,y-.05,1.25,.14,.3,.5,K,.03);h=box(x+s*.62,y-.22,1.42,.08,.13,.3,RP if s<0 else GP,.03);h.rotation_euler=(.35,0,0)
        cyl(x+s*.62,y-.34,1.22,.018,.3,ST,(.9,0,0))
        c=bpy.data.curves.new('h','CURVE');c.dimensions='3D';c.bevel_depth=.024;sp=c.splines.new('BEZIER');sp.bezier_points.add(2)
        for q,p in zip(sp.bezier_points,[(x+s*.62,y-.2,1.3),(x+s*.82,y-.42,.42),(x+s*.6,y-.12,1.85)]):
            q.co=p;q.handle_left_type=q.handle_right_type='AUTO'
        o=bpy.data.objects.new('h',c);c.materials.append(K);S.collection.objects.link(o)
for x in(-4,0,4):
    for y0 in([2.4,6.8] if x else [2.4,6.8]):
        box(x,y0,.09,2.9,1.25,.18,CON,.05);box(x,y0-.63,.1,2.8,.02,.1,Y)
        if x: pump(x+(.95 if x<0 else -.95),y0)
        else: pump(x,y0)
        for s in(-1,1):cyl(x+s*1.32,y0-.42,.5,.05,.8,Y if s>0 else RP)
# shop
box(0,15,1.9,15,4,3.8,WALL);box(0,12.95,3.35,15.1,.15,.7,G);box(0,12.9,2.93,15.1,.15,.06,W)
for i in range(7):
    if i!=3:box(-6+i*2,12.97,1.55,1.75,.06,2.3,WARM)
    box(-7+i*2,12.9,1.5,.08,.12,3,K)
box(0,12.97,1.35,1.7,.05,2.6,SCR)
for i in range(7):
    if i!=3:
        for z in(.7,1.25,1.8):
            for k in range(7):box(-6.65+i*2+k*.22,12.9,z+.14,.15,.04,random.uniform(.16,.36),random.choice([RP,GP,Y,K,WP]))
            box(-6+i*2,12.9,z-.04,1.7,.05,.03,K)
# roof sign
c=bpy.data.curves.new('t','FONT');c.body='FUEL UPDATE';c.font=bpy.data.fonts.load('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
c.size=1.75;c.extrude=.09;c.bevel_depth=.012;c.align_x='CENTER';c.space_character=1.06
o=bpy.data.objects.new('t',c);o.location=(0,.35,zc+1.32);o.rotation_euler=(math.pi/2,0,0);c.materials.append(mat('sign',(1,.42,.03),.3,0,2.3));S.collection.objects.link(o)
for x in(-2.4,-.9,.9,2.4):cyl(x,.62,zc+1.7,.035,1.2,ST)
box(0,.5,zc+1.36,8.6,.08,.05,ST)
# distant bokeh lights
for i in range(70):
    x=random.uniform(-45,45);y=random.uniform(45,75);bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(.06,.16),location=(x,y,random.uniform(.8,5)),segments=10,ring_count=6)
    bpy.context.object.data.materials.append(random.choice([WARM,LED,R,SCR]))
area(-9,-9,7,5,260,(.55,1,.75),(math.radians(50),0,math.radians(-40)))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.006,.034,.02,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
# camera
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
co.location=(-6.2,-17.5,1.35);t=Vector((-.15,2,3.3));d=t-co.location;co.rotation_euler=(math.pi/2,0,-math.atan2(d.x,d.y))
cam.sensor_fit='HORIZONTAL';cam.lens=46.5;cam.shift_y=.105;cam.dof.use_dof=True;cam.dof.focus_distance=20;cam.dof.aperture_fstop=1.4
S.render.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.cycles.device='CPU'
S.render.resolution_x=1080;S.render.resolution_y=1350;S.render.resolution_percentage=pc
S.view_settings.view_transform='AgX'
try:S.view_settings.look='AgX - Medium High Contrast'
except Exception as e:print(e)
S.render.image_settings.file_format='PNG';S.render.filepath=out;bpy.ops.render.render(write_still=True)
