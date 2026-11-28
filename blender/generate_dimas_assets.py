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
    # face: eyes, brows, nose, smile
    for side in (-1,1):
        uv(name+"_eye",(side*.15,-.355,3.29),(.055,.035,.07),BLACK,root,12,8)
        cube(name+"_brow",(side*.15,-.37,3.40),(.14,.035,.035),hair,.015,root)
    uv(name+"_nose",(0,-.39,3.19),(.055,.055,.075),skin,root)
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

    # Rigid weights keep the stylized blockout parts attached to the correct bones.
    for obj in list(root.children):
        if obj.type != "MESH":
            continue
        n=obj.name.lower()
        side="L" if obj.location.x < 0 else "R"
        if "_torso" in n or "_neck" in n:
            bone="spine"
        elif any(k in n for k in ("_head","_hair","_curl","_eye","_brow","_nose")):
            bone="head"
        elif "_upper_arm" in n:
            bone="upper_arm."+side
        elif any(k in n for k in ("_forearm","_hand","wristband")):
            bone="forearm."+side
        elif "_thigh" in n:
            bone="thigh."+side
        elif "_shin" in n:
            bone="shin."+side
        elif any(k in n for k in ("_sneaker","_sole")):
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
    for i in range(5):
        x=-8+i*4
        cube(f"House_{i+1}_body",(x,7,1.5),(3.1,2.8,3),WALL,.08)
        cube(f"House_{i+1}_roof",(x,7,3.2),(3.5,3.1,.28),BLUE,.04)
        cube(f"House_{i+1}_door",(x,5.57,.9),(.7,.08,1.8),HAIR,.025)
        for side in (-1,1):
            cube(f"House_{i+1}_window",(x+side*.9,5.55,2),(.55,.08,.55),WHITE,.025)
    for x in (-9,-5,0,5,9):
        cube("Sidewalk",(x,0,.02),(1.4,1,.12),WALL,.03)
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

def main():
    clear_scene()
    dimas=make_character("DIMAS",0)
    rig=add_basic_armature(dimas)
    walk_action=animate_root(rig,"DIMAS_WALK_BLOCKOUT",2.5,48,.08)
    # Reusable action-library clips for blocking scenes. Keep walk active by default.
    create_pose_action(rig,"DIMAS_RUN_BLOCKOUT",24,.82,.18, .55)
    create_pose_action(rig,"DIMAS_IDLE_BREATHING",48,.025,.025,.035)
    create_pose_action(rig,"DIMAS_JUMP_BLOCKOUT",32,.16,.32,.12)
    rig.animation_data.action=walk_action
    # supporting cast silhouettes with distinct palette/material accents
    make_character("BIMO",-2.2,shirt=BLUE,pants=GREY)
    make_character("RENO",2.2,shirt=mat("Reno | rust",(.42,.16,.09)),pants=GREY)
    make_character("NISA",4.4,shirt=mat("Nisa | teal",(.08,.32,.30)),pants=GREY)
    environment()
    out_dir=os.path.abspath(os.getcwd())
    # Save the editable scene before preview rendering so the main asset survives
    # even if a headless renderer fails on a runner.
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir,"dimas_starter_scene.blend"))
    bpy.context.scene.render.filepath=os.path.join(out_dir,"dimas_preview.png")
    bpy.ops.render.render(write_still=True)
    print("DIMAS starter scene created. See docs/BLENDER_STARTER.md for limitations.")

if __name__=="__main__": main()
