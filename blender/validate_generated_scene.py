"""Validate the generated DIMAS Blender scene in background CI."""
import bpy
import sys

errors = []
root = bpy.data.objects.get("DIMAS_ROOT")
rig = bpy.data.objects.get("DIMAS_ROOT_RIG")
if root is None:
    errors.append("Missing DIMAS_ROOT character object")
if rig is None or rig.type != "ARMATURE":
    errors.append("Missing DIMAS_ROOT_RIG armature")

expected_actions = {
    "DIMAS_WALK_BLOCKOUT",
    "DIMAS_RUN_BLOCKOUT",
    "DIMAS_IDLE_BREATHING",
    "DIMAS_JUMP_BLOCKOUT",
}
missing = expected_actions - set(bpy.data.actions.keys())
if missing:
    errors.append("Missing animation actions: " + ", ".join(sorted(missing)))

if rig is not None:
    required_bones = {
        "root", "spine", "head",
        "upper_arm.L", "upper_arm.R",
        "forearm.L", "forearm.R",
        "thigh.L", "thigh.R",
        "shin.L", "shin.R",
        "foot.L", "foot.R",
    }
    missing_bones = required_bones - set(rig.data.bones.keys())
    if missing_bones:
        errors.append("Missing rig bones: " + ", ".join(sorted(missing_bones)))

    bound_meshes = [
        obj for obj in bpy.data.objects
        if obj.type == "MESH"
        and any(mod.type == "ARMATURE" and mod.object == rig for mod in obj.modifiers)
    ]
    if len(bound_meshes) < 15:
        errors.append("Expected at least 15 mesh parts bound to the Dimas armature; found %d" % len(bound_meshes))

for action_name in expected_actions:
    action = bpy.data.actions.get(action_name)
    if action is not None and not any(len(fc.keyframe_points) for fc in action.fcurves):
        errors.append("Animation action has no keyframes: " + action_name)

if errors:
    print("DIMAS SCENE VALIDATION FAILED")
    for error in errors:
        print("ERROR:", error)
    sys.exit(1)

print("DIMAS SCENE VALIDATION PASSED")
print("Validated actions:", ", ".join(sorted(expected_actions)))
print("Bound character meshes:", len(bound_meshes))
print("Rig bones:", len(rig.data.bones))
