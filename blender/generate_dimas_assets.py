"""Generate a starter stylized 3D DIMAS character pack in Blender.
Run: blender --background --python blender/generate_dimas_assets.py
Creates editable primitive-based characters, a simple armature, walk/run actions,
and a basic Kompleks Cendana Asri blockout scene. This is a procedural starter,
not a finished production sculpt or mocap rig.
"""
import bpy, math, os
from mathutils import Vector

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    # Keep module-level materials alive; deleting unused datablocks here
    # invalidates the material references created before main() runs.
    for action in list(bpy.data.actions):
        if action.users == 0:
            bpy.data.actions.remove(action)

def mat(name, color, roughness=0.72):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.roughness=roughness
    return m

SKIN=mat("Skin | warm medium",(.55,.31,.20))
HAIR=mat("Hair | dark brown",(.075,.035,.022))
BLACK=mat("Clothing | charcoal black",(.018,.018,.022))
GREY=mat("Cargo | slate grey",(.22,.24,.27))
WHITE=mat("Sneaker | off white",(.82,.82,.78))
RUBBER=mat("Sole | near black",(.025,.025,.03))
BLUE=mat("Accent | muted blue",(.12,.28,.42))
GREEN=mat("Environment | garden green",(.12,.28,.13))
LEAF=mat("Environment | leaf green",(.16,.38,.17))
BARK=mat("Environment | tree bark",(.20,.10,.055))
METAL=mat("Environment | painted metal",(.16,.18,.19))
YELLOW=mat("Environment | road marking",(.92,.68,.12))
WALL=mat("Environment | warm plaster",(.63,.48,.34))
ROAD=mat("Environment | asphalt",(.10,.11,.12))

def uv(name, loc, scale, material, parent=None, seg=16, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: o.parent=parent
    return o

def cube(name, loc, scale, material, bevel=.08, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Soft geometric edges","BEVEL"); mod.width=bevel; mod.segments=2
    if parent: o.parent=parent
    return o

def limb(name, a, b, radius, material, parent=None):
    mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
    o=uv(name,mid,(radius,radius,vec.length/2+radius*.35),material,parent)
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=vec.to_track_quat("Z","Y")
    return o

def make_character(name, x, hair=HAIR, shirt=BLACK, pants=GREY, skin=SKIN, shoes=WHITE):
    root=bpy.data.objects.new(name+"_ROOT",None); bpy.context.collection.objects.link(root); root.location.x=x
    # body proportions: stylized geometric silhouette, soft rounded edges
    cube(name+"_torso",(0,0,2.25),(.82,.43,1.05),shirt,.14,root)
    uv(name+"_neck",(0,0,2.83),(.16,.16,.18),skin,root)
    uv(name+"_head",(0,0,3.23),(.43,.39,.49),skin,root)
    uv(name+"_hair_cap",(0,0,3.56),(.46,.42,.28),hair,root)
    # distinct curls as small clumps
    for i in range(9):
        ang=(i/9)*math.tau
        uv(name+f"_curl_{i}",(math.cos(ang)*.31,math.sin(ang)*.28,3.68+(.035 if i%2 else 0)),(.13,.13,.14),hair,root,12,8)
    # face: ears, layered eyes, brows, nose and a subtle smile
    for side in (-1,1):
        uv(name+"_ear",(side*.405,-.005,3.22),(.10,.12,.16),skin,root,12,8)
        uv(name+"_eye_white",(side*.15,-.365,3.30),(.075,.035,.085),WHITE,root,12,8)
        uv(name+"_iris",(side*.15,-.397,3.30),(.037,.018,.047),HAIR,root,12,8)
        uv(name+"_pupil",(side*.15,-.412,3.30),(.018,.012,.026),BLACK,root,10,6)
        cube(name+"_brow",(side*.15,-.37,3.42),(.15,.035,.035),hair,.015,root)
    uv(name+"_nose",(0,-.39,3.19),(.055,.055,.075),skin,root)
    cube(name+"_mouth",(0,-.385,3.075),(.13,.025,.022),HAIR,.01,root)
    # clothing construction details: collar, sleeve cuffs and cargo pockets
    cube(name+"_shirt_collar",(0,-.225,2.72),(.28,.035,.12),BLACK,.035,root)
    for side in (-1,1):
        cube(name+"_cargo_pocket",(side*.22,-.225,1.24),(.22,.055,.24),pants,.025,root)
        cube(name+"_cargo_flap",(side*.22,-.26,1.34),(.23,.025,.07),pants,.012,root)
        cube(name+"_sleeve_cuff",(side*.57,0,2.12),(.22,.25,.09),shirt,.025,root)
    # arms
    for side in (-1,1):
        limb(name+"_upper_arm",(side*.48,0,2.62),(side*.60,0,2.10),.13,shirt,root)
        limb(name+"_forearm",(side*.60,0,2.10),(side*.62,-.01,1.68),.105,skin,root)
        uv(name+"_hand",(side*.62,-.02,1.58),(.12,.10,.14),skin,root)
    # cargo legs and shoes
    for side in (-1,1):
        lx=side*.22
        limb(name+"_thigh",(lx,0,1.82),(lx,0,1.08),.17,pants,root)
        limb(name+"_shin",(lx,0,1.08),(lx,0,.34),.12,pants,root)
        cube(name+"_sneaker",(lx,-.12,.19),(.28,.48,.20),shoes,.055,root)
        cube(name+"_shoe_tongue",(lx,-.30,.25),(.13,.035,.12),WHITE,.025,root)
        for lace in range(3):
            cube(name+"_shoelace",(lx,-.325,.27+lace*.025),(.14,.018,.012),RUBBER,.006,root)
        cube(name+"_sole",(lx,-.12,.095),(.29,.49,.055),RUBBER,.02,root)
    # wristband on Dimas' left wrist
    if name=="DIMAS":
        cube(name+"_black_wristband",(-.64,-.015,1.72),(.22,.13,.10),RUBBER,.025,root)
    root["character_name"]=name
    return root

def add_basic_armature(root):
    """Create a deform rig and bind each geometric body part to its matching bone."""
    arm_data=bpy.data.armatures.new(root.name+"_RIG_DATA")
    rig=bpy.data.objects.new(root.name+"_RIG",arm_data); bpy.context.collection.objects.link(rig)
    rig.parent=root
    rig.location=(0,0,0); rig.rotation_euler=(0,0,0); rig.scale=(1,1,1)
    bpy.context.view_layer.objects.active=rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones=[
        ("root",(0,0,0),(0,0,.5),None),
        ("spine",(0,0,.5),(0,0,2.7),"root"),
        ("head",(0,0,2.7),(0,0,3.7),"spine"),
        ("upper_arm.L",(-.4,0,2.6),(-.6,0,2.1),"spine"),
        ("forearm.L",(-.6,0,2.1),(-.62,0,1.65),"upper_arm.L"),
        ("upper_arm.R",(.4,0,2.6),(.6,0,2.1),"spine"),
        ("forearm.R",(.6,0,2.1),(.62,0,1.65),"upper_arm.R"),
        ("thigh.L",(-.22,0,1.9),(-.22,0,1.08),"root"),
        ("shin.L",(-.22,0,1.08),(-.22,0,.34),"thigh.L"),
        ("foot.L",(-.22,0,.34),(-.22,-.35,.16),"shin.L"),
        ("thigh.R",(.22,0,1.9),(.22,0,1.08),"root"),
        ("shin.R",(.22,0,1.08),(.22,0,.34),"thigh.R"),
        ("foot.R",(.22,0,.34),(.22,-.35,.16),"shin.R")]
    for name,head,tail,parent in bones:
        b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
        if parent: b.parent=arm_data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT"); rig.select_set(False)

    # Rigid weights keep body parts and secondary details attached to the correct bones, including face, collar, pockets, cuffs and shoe laces.
    for obj in list(root.children):
        if obj.type != "MESH":
            continue
        n=obj.name.lower()
        side="L" if obj.location.x < 0 else "R"
        if "_torso" in n or "_neck" in n:
            bone="spine"
        elif any(k in n for k in ("_head","_hair","_curl","_eye","_brow","_nose","_ear","_mouth")):
            bone="head"
        elif "_shirt_collar" in n:
            bone="spine"
        elif "_cargo_pocket" in n or "_cargo_flap" in n:
            bone="thigh."+side
        elif "_sleeve_cuff" in n:
            bone="upper_arm."+side
        elif "_upper_arm" in n:
            bone="upper_arm."+side
        elif any(k in n for k in ("_forearm","_hand","wristband")):
            bone="forearm."+side
        elif "_thigh" in n:
            bone="thigh."+side
        elif "_shin" in n:
            bone="shin."+side
        elif any(k in n for k in ("_sneaker","_sole","_shoe_tongue","_shoelace")):
            bone="foot."+side
        else:
            continue
        group=obj.vertex_groups.new(name=bone)
        if len(obj.data.vertices):
            group.add(list(range(len(obj.data.vertices))),1.0,"REPLACE")
        mod=obj.modifiers.new("Character deformation rig","ARMATURE")
        mod.object=rig
        mod.use_vertex_groups=True
    rig["note"]="Rigid-weighted starter rig. Body parts are bound to named bones; refine weights and facial controls for production."
    return rig

def animate_root(rig, action_name, distance, frames, bounce):
    rig.animation_data_create(); action=bpy.data.actions.new(action_name); rig.animation_data.action=action
    pb=rig.pose.bones.get("root")
    # Animate rig object for simple blocking preview
    for f,loc in [(1,0),(frames//2,distance/2),(frames,distance)]:
        rig.location.x=loc; rig.keyframe_insert(data_path="location",frame=f,group="Root")
    for f,z in [(1,0),(frames//4,bounce),(frames//2,0),(3*frames//4,bounce),(frames,0)]:
        rig.location.z=z; rig.keyframe_insert(data_path="location",frame=f,group="Root")
    # Alternating limb poses create a readable walk-blocking cycle.
    pose=rig.pose
    keys=[(1,-.48),(13,0),(25,.48),(37,0),(48,-.48)]
    for bone_name,phase in [
        ("thigh.L",1),("thigh.R",-1),
        ("upper_arm.L",-1),("upper_arm.R",1)]:
        pb=pose.bones.get(bone_name)
        if pb:
            pb.rotation_mode="XYZ"
            for frame,angle in keys:
                pb.rotation_euler.y=angle*phase
                pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bone_name)
    for fc in action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation="BEZIER"
    return action

def create_pose_action(rig, action_name, frames, stride, bounce=0.0, arm_swing=0.0):
    """Create a reusable named pose-cycle action on the character armature."""
    rig.animation_data_create()
    action=bpy.data.actions.new(action_name)
    rig.animation_data.action=action
    keyframes=[(1,-1.0),(frames//4,0.0),(frames//2,1.0),(3*frames//4,0.0),(frames,-1.0)]
    for bone_name,phase in [
        ("thigh.L",1),("thigh.R",-1),
        ("upper_arm.L",-1),("upper_arm.R",1)]:
        pb=rig.pose.bones.get(bone_name)
        if not pb:
            continue
        pb.rotation_mode="XYZ"
        amplitude=stride if bone_name.startswith("thigh") else arm_swing
        for frame,value in keyframes:
            pb.rotation_euler.y=value*phase*amplitude
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bone_name)
    for frame,value in [(1,0),(frames//4,bounce),(frames//2,0),(3*frames//4,bounce),(frames,0)]:
        pb=rig.pose.bones.get("spine")
        if pb:
            pb.rotation_mode="XYZ"
            pb.rotation_euler.x=value*0.08
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group="spine")
    for fc in action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation="BEZIER"
    action["motion_type"]=action_name.lower()
    return action


def environment():
    cube("Street",(0,2,-.18),(22,9,.3),ROAD,.02)
    # lane dashes, curbs and a textured drainage edge
    for i in range(7):
        cube("Road_center_dashed_line",( -9+i*3,2,-.015),(1.35,.075,.025),YELLOW,.01)
    cube("Left_curb",(0,-2.65,-.015),(22,.22,.18),WALL,.025)
    cube("Right_curb",(0,6.55,-.015),(22,.22,.18),WALL,.025)
    for i in range(12):
        cube("Drain_grate",( -10+i*1.8,-2.48,.085),(.75,.12,.025),METAL,.008)
    for i in range(5):
        x=-8+i*4
        cube(f"House_{i+1}_body",(x,7,1.5),(3.1,2.8,3),WALL,.08)
        cube(f"House_{i+1}_roof",(x,7,3.2),(3.5,3.1,.28),BLUE,.04)
        cube(f"House_{i+1}_door",(x,5.57,.9),(.7,.08,1.8),HAIR,.025)
        for side in (-1,1):
            cube(f"House_{i+1}_window",(x+side*.9,5.55,2),(.55,.08,.55),WHITE,.025)
    for x in (-9,-5,0,5,9):
        cube("Sidewalk",(x,0,.02),(1.4,1,.12),WALL,.03)
    # trees, low fences, street lamps and a complex entrance sign
    for x in (-9,-4.8,4.8,9):
        cube("Tree_trunk",(x,-.2,1.05),(.28,.30,2.1),BARK,.05)
        uv("Tree_crown",(x,-.2,2.65),(.95,.82,1.05),LEAF,None,16,10)
        for dx,dz in [(-.48,.2),(.42,.35),(0,-.42)]:
            uv("Tree_leaf_cluster",(x+dx,-.24,2.65+dz),(.48,.42,.52),GREEN,None,12,8)
    for x in (-7,-5.8,5.8,7):
        cube("Fence_post",(x,-1.45,.65),(.12,.12,1.3),METAL,.025)
    for y in (-1.2,-.6,0):
        cube("Fence_rail",(-6.4,y,.65),(1.3,.08,.09),METAL,.02)
    for x in (-10,10):
        cube("Street_lamp_post",(x,-2,2.1),(.10,.10,4.2),METAL,.025)
        cube("Street_lamp_head",(x,-2,4.2),(.55,.28,.16),YELLOW,.06)
    cube("Complex_gate_sign",(0,8.7,2.2),(3.5,.22,.75),BLUE,.06)
    cube("Complex_gate_left",( -2,8.7,1.05),(.18,.18,2.1),METAL,.03)
    cube("Complex_gate_right",(2,8.7,1.05),(.18,.18,2.1),METAL,.03)
    # camera and light for a useful preview render
    bpy.ops.object.light_add(type="AREA", location=(0,-6,9))
    light=bpy.context.object; light.name="Large soft key"; light.data.energy=1600; light.data.shape="DISK"; light.data.size=7
    bpy.ops.object.camera_add(location=(7,-12,6))
    cam=bpy.context.object; cam.name="Preview_Camera"; cam.rotation_euler=(math.radians(68),0,math.radians(28))
    bpy.context.scene.camera=cam
    # Workbench is stable on headless CI and still previews the material palette.
    bpy.context.scene.render.engine="BLENDER_WORKBENCH"
    bpy.context.scene.display.shading.light="STUDIO"
    bpy.context.scene.display.shading.color_type="MATERIAL"
    bpy.context.scene.display.shading.show_shadows=True
    bpy.context.scene.render.resolution_x=540; bpy.context.scene.render.resolution_y=960
    bpy.context.scene.render.resolution_percentage=100
    bpy.context.scene.frame_end=48

def create_environment_sets():
    """Create distinct reusable environment blockouts in dedicated collections."""
    scene_collection=bpy.context.scene.collection

    def build_collection(name, builder):
        collection=bpy.data.collections.new(name)
        scene_collection.children.link(collection)
        before=set(bpy.data.objects)
        builder()
        created=set(bpy.data.objects)-before
        for obj in created:
            for old_collection in list(obj.users_collection):
                old_collection.objects.unlink(obj)
            collection.objects.link(obj)

    def dimas_house():
        x=30
        cube("DimasHouse_Floor",(x,0,0),(12,10,.22),WALL,.04)
        cube("DimasHouse_BackWall",(x,4,1.6),(12,.22,3.2),WALL,.04)
        cube("DimasHouse_LeftWall",(x-6,0,1.6),(.22,8,3.2),WALL,.04)
        cube("DimasHouse_RightWall",(x+6,0,1.6),(.22,8,3.2),WALL,.04)
        cube("DimasHouse_Sofa",(x-2,-1,.65),(3.2,1.1,1.1),BLUE,.18)
        cube("DimasHouse_CoffeeTable",(x,-1,.42),(2,.9,.18),BARK,.06)
        cube("DimasHouse_TVStand",(x+3,2,.45),(2.2,.6,.9),BARK,.05)
        cube("DimasHouse_TV",(x+3,1.65,1.55),(1.8,.12,1.1),BLACK,.04)
        cube("DimasHouse_DiningTable",(x-3,2,.8),(2.2,1.2,.12),BARK,.04)
        for dx in (-3.7,-2.3):
            cube("DimasHouse_Chair",(x+dx,2,0.48),(.55,.55,.95),BLUE,.05)
        cube("DimasHouse_Bed",(x+3,-2,.45),(3.2,3.6,.55),WHITE,.08)
        cube("DimasHouse_Wardrobe",(x+5,2,1.35),(1.2,1,2.7),BARK,.06)

    def school():
        x=60
        cube("School_Courtyard",(x,0,-.12),(18,14,.24),ROAD,.03)
        cube("School_MainBuilding",(x,5,2.4),(13,2.2,4.8),WALL,.06)
        cube("School_Roof",(x,5,4.9),(13.5,2.6,.25),BLUE,.04)
        for i in range(5):
            px=x-5+i*2.5
            cube("School_ClassroomDoor",(px,3.82,1.25),(.9,.12,2.5),BARK,.025)
            cube("School_UpperWindow",(px,3.8,3.5),(1.1,.08,.8),WHITE,.02)
        cube("School_FlagPole",(x-7,-3,3),(.08,.08,6),METAL,.02)
        cube("School_Flag",(x-6.55,-3,5.35),(.9,.06,.55),YELLOW,.02)
        cube("School_BasketballHoopPost",(x+7,-2,2.3),(.12,.12,4.6),METAL,.02)
        cube("School_BasketballBackboard",(x+7,-2,4.4),(1.2,.12,.8),WHITE,.03)
        uv("School_BasketballRim",(x+7,-2.65,4.05),(.42,.08,.08),YELLOW,None,16,8)
        for px in (x-8,x+8):
            cube("School_GatePost",(px,-5,1.5),(.25,.25,3),METAL,.03)
        cube("School_GateBeam",(x,-5,2.9),(16,.25,.22),BLUE,.03)

    def warung():
        x=90
        cube("Warung_Floor",(x,0,0),(8,7,.2),WALL,.03)
        for px in (x-4,x+4):
            cube("Warung_Support",(px,1,1.8),(.18,.18,3.6),BARK,.03)
        cube("Warung_Counter",(x,-1,1),(6,.8,1.2),BARK,.05)
        cube("Warung_Roof",(x,1,3.7),(8,7,.25),BLUE,.04)
        cube("Warung_Awning",(x,-2.7,2.8),(8,1.5,.16),YELLOW,.03)
        for i in range(4):
            cube("Warung_Shelf",(x-2.5+i*1.6,1.5,2.1),(1.2,.25,1.4),BARK,.03)
        for i in range(3):
            cube("Warung_Stool",(x-2+i*2,-3,.45),(.55,.55,.9),METAL,.04)
        cube("Warung_Signboard",(x,-2.95,3.35),(3,.12,.55),BLUE,.03)

    def pos_ronda():
        x=120
        cube("PosRonda_Platform",(x,0,.08),(6,5,.2),WALL,.03)
        for px in (x-2.7,x+2.7):
            for py in (-2,2):
                cube("PosRonda_Pillar",(px,py,1.4),(.18,.18,2.8),BARK,.025)
        cube("PosRonda_Roof",(x,0,2.9),(6.5,5.5,.3),BLUE,.05)
        cube("PosRonda_Bench",(x,-1,.65),(3,.55,.9),BARK,.05)
        cube("PosRonda_Table",(x,1,.85),(1.2,.8,.12),BARK,.03)
        cube("PosRonda_BulletinBoard",(x,1.92,1.8),(2,.12,1.2),WALL,.03)

    def taman():
        x=150
        cube("Park_Grass",(x,0,-.12),(16,14,.24),GREEN,.03)
        cube("Park_Path",(x,0,.02),(2.4,14,.08),WALL,.03)
        for px in (x-5,x+5):
            cube("Park_TreeTrunk",(px,1,1.4),(.35,.35,2.8),BARK,.05)
            uv("Park_TreeCanopy",(px,1,3.3),(1.2,1.1,1.35),LEAF,None,16,10)
        cube("Park_BenchSeat",(x-2,-2,.55),(2.4,.5,.12),BARK,.04)
        cube("Park_BenchBack",(x-2,-1.78,.95),(2.4,.12,.8),BARK,.04)
        for px in (x-6,x+6):
            cube("Park_LampPost",(px,-3,1.8),(.12,.12,3.6),METAL,.025)
            uv("Park_Lamp",(px,-3,3.7),(.25,.25,.18),YELLOW,None,12,8)
        cube("Park_PlaygroundMat",(x+3,2,.08),(4,3,.12),BLUE,.03)
        cube("Park_Slide",(x+3,2,1.0),(.18,2,1.8),YELLOW,.03)

    build_collection("SET_01_DIMAS_HOUSE_INTERIOR",dimas_house)
    build_collection("SET_02_SMA_CENDANA_ASRI",school)
    build_collection("SET_03_WARUNG_BU_TINI",warung)
    build_collection("SET_04_POS_RONDA",pos_ronda)
    build_collection("SET_05_TAMAN_KOMPLEKS",taman)



def create_ep002_props():
    """Create reusable, clearly named blockout props for Episode 02."""
    collection=bpy.data.collections.new("PROPS_EP002_UANG_JAJAN")
    bpy.context.scene.collection.children.link(collection)
    before=set(bpy.data.objects)
    # Props are staged beside the house set; shot staging can move them later.
    x=30
    cube("EP002_SchoolBag_Main",(x+1.8,-1.0,0.72),(0.72,.38,.95),BLUE,.16)
    cube("EP002_SchoolBag_FrontPocket",(x+1.8,-1.23,.48),(.52,.12,.34),BLACK,.08)
    cube("EP002_SchoolBag_TopFlap",(x+1.8,-1.0,1.20),(.76,.42,.12),BLUE,.05)
    cube("EP002_Wallet_Body",(x-.8,-1.0,.18),(.34,.24,.07),BLACK,.035)
    cube("EP002_Wallet_Fold",(x-.8,-1.0,.22),(.32,.23,.025),GREY,.01)
    for i in range(3):
        cube("EP002_Banknote_%02d"%i,(x-.25+i*.12,-1.0,.16+i*.008),(.42,.20,.012),GREEN,.006)
    for i in range(3):
        cube("EP002_SchoolBook_%02d"%i,(x+2.8+i*.10,1.0,.18+i*.10),(.62,.82,.12),[BLUE,GREEN,YELLOW][i],.025)
    uv("EP002_SmallToy_Ball",(x+3.6,-1.2,.18),(.18,.18,.18),YELLOW,None,16,10)
    # Episode 01 story props share the same managed prop collection.
    cube("EP001_Phone_Body",(x+1.0,-1.8,.22),(.22,.12,.035),BLACK,.025)
    cube("EP001_Phone_Screen",(x+1.0,-1.8,.242),(.19,.095,.008),BLUE,.012)
    cube("EP001_Sock_Left",(x+2.0,-1.8,.12),(.32,.12,.08),WHITE,.035)
    cube("EP001_Sock_Right",(x+2.35,-1.8,.12),(.32,.12,.08),WHITE,.035)
    cube("EP001_Folded_Uniform",(x+3.0,-1.8,.22),(.62,.42,.16),WHITE,.04)
    cube("EP001_Bread",(x-2.2,1.5,.92),(.34,.18,.10),YELLOW,.05)
    cube("EP001_Water_Bottle",(x-2.7,1.5,.50),(.16,.16,.72),BLUE,.05)
    cube("EP001_School_Bag",(x+1.8,-1.0,.72),(.72,.38,.95),BLUE,.16)
    for obj in set(bpy.data.objects)-before:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)


def main():
    clear_scene()
    dimas=make_character("DIMAS",0)
    rig=add_basic_armature(dimas)
    walk_action=animate_root(rig,"DIMAS_WALK_BLOCKOUT",2.5,48,.08)
    # Reusable action-library clips for blocking scenes. Keep walk active by default.
    create_pose_action(rig,"DIMAS_RUN_BLOCKOUT",24,.82,.18, .55)
    create_pose_action(rig,"DIMAS_IDLE_BREATHING",48,.025,.025,.035)
    create_pose_action(rig,"DIMAS_JUMP_BLOCKOUT",32,.16,.32,.12)
    create_pose_action(rig,"DIMAS_SEARCH_BLOCKOUT",48,.06,.025,.28)
    create_pose_action(rig,"DIMAS_APOLOGIZE_BLOCKOUT",48,.015,.015,.20)
    rig.animation_data.action=walk_action
    # Supporting cast: blockout meshes plus independent reusable rigs and idle/walk clips.
    # Keep non-featured cast isolated so they never leak into unrelated shots.
    for extra_name, extra_x, extra_shirt in [
        ("BIMO",-2.2,BLUE),
        ("RENO",2.2,mat("Reno | rust",(.42,.16,.09))),
        ("NISA",4.4,mat("Nisa | teal",(.08,.32,.30))),
    ]:
        make_character(extra_name,extra_x,shirt=extra_shirt,pants=GREY)
        extra_collection=bpy.data.collections.new("CHARACTER_"+extra_name)
        bpy.context.scene.collection.children.link(extra_collection)
        for extra_object in list(bpy.data.objects):
            if extra_object.name.startswith(extra_name+"_"):
                for old_collection in list(extra_object.users_collection):
                    old_collection.objects.unlink(extra_object)
                extra_collection.objects.link(extra_object)
        extra_collection.hide_render=True

    support_specs = [
        ("RAKA",7.0,mat("Raka | mustard",(.62,.39,.10)),GREY),
        ("IBU_SRI",9.5,mat("Ibu Sri | plum",(.34,.13,.28)),mat("Ibu Sri | dark skirt",(.16,.12,.18))),
        ("BU_TINI",12.0,mat("Bu Tini | olive",(.30,.34,.12)),mat("Bu Tini | brown",(.24,.15,.09))),
        ("BUDI",14.5,mat("Ayah Budi | navy",(.10,.18,.32)),mat("Ayah Budi | charcoal",(.12,.13,.16))),
        ("DINA",17.0,mat("Dina | coral",(.55,.20,.18)),mat("Dina | dark",(.18,.18,.22))),
        ("PAK_JOKO",19.5,mat("Pak Joko | green",(.18,.30,.20)),mat("Pak Joko | brown",(.24,.15,.09))),
    ]
    for character_name, x_pos, shirt_mat, pants_mat in support_specs:
        character_root=make_character(character_name,x_pos,shirt=shirt_mat,pants=pants_mat)
        character_rig=add_basic_armature(character_root)
        character_collection=bpy.data.collections.new("CHARACTER_"+character_name)
        bpy.context.scene.collection.children.link(character_collection)
        for character_object in list(bpy.data.objects):
            if character_object.name.startswith(character_name+"_"):
                for old_collection in list(character_object.users_collection):
                    old_collection.objects.unlink(character_object)
                character_collection.objects.link(character_object)
        create_pose_action(character_rig,character_name+"_IDLE_BREATHING",48,.025,.025,.035)
        create_pose_action(character_rig,character_name+"_WALK_BLOCKOUT",48,.42,.06,.32)
        if character_name == "RAKA":
            create_pose_action(character_rig,"RAKA_REACT_BLOCKOUT",48,.03,.06,.48)
        else:
            create_pose_action(character_rig,character_name+"_TALK_BLOCKOUT",48,.015,.015,.22)
        character_rig.animation_data.action=bpy.data.actions[character_name+"_IDLE_BREATHING"]
    environment()
    create_environment_sets()
    create_ep002_props()
    out_dir=os.path.abspath(os.getcwd())
    # Save the editable scene before preview rendering so the main asset survives
    # even if a headless renderer fails on a runner.
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir,"dimas_starter_scene.blend"))
    bpy.context.scene.render.filepath=os.path.join(out_dir,"dimas_preview.png")
    bpy.ops.render.render(write_still=True)
    print("DIMAS starter scene created. See docs/BLENDER_STARTER.md for limitations.")

if __name__=="__main__": main()
