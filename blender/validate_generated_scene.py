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
    "DIMAS_SEARCH_BLOCKOUT",
    "DIMAS_APOLOGIZE_BLOCKOUT",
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

    # Regression checks: secondary details must deform with their intended bones.
    detail_bone_checks = {
        "DIMAS_ear": "head",
        "DIMAS_mouth": "head",
        "DIMAS_shirt_collar": "spine",
        "DIMAS_cargo_pocket": "thigh.",
        "DIMAS_cargo_flap": "thigh.",
        "DIMAS_sleeve_cuff": "upper_arm.",
        "DIMAS_shoe_tongue": "foot.",
        "DIMAS_shoelace": "foot.",
    }
    for prefix, expected_bone in detail_bone_checks.items():
        matches = [obj for obj in bpy.data.objects if obj.type == "MESH" and obj.name.startswith(prefix)]
        if not matches:
            errors.append("Missing expected character detail mesh: " + prefix)
            continue
        for obj in matches:
            groups = {group.name for group in obj.vertex_groups}
            if not any(name == expected_bone or name.startswith(expected_bone) for name in groups):
                errors.append("%s is not weighted to expected bone group %s" % (obj.name, expected_bone))
            if not any(mod.type == "ARMATURE" and mod.object == rig for mod in obj.modifiers):
                errors.append("%s has no Dimas armature modifier" % obj.name)

supporting_characters = ("RAKA", "IBU_SRI", "BU_TINI", "BUDI", "DINA", "PAK_JOKO")
support_actions = []
for character_name in supporting_characters:
    character_root = bpy.data.objects.get(character_name + "_ROOT")
    character_rig = bpy.data.objects.get(character_name + "_ROOT_RIG")
    if character_root is None:
        errors.append("Missing supporting character root: " + character_name)
    if character_rig is None or character_rig.type != "ARMATURE":
        errors.append("Missing supporting character rig: " + character_name)
        continue
    required_support_actions = {
        character_name + "_IDLE_BREATHING",
        character_name + "_WALK_BLOCKOUT",
    }
    if character_name == "RAKA":
        required_support_actions.add("RAKA_REACT_BLOCKOUT")
    else:
        required_support_actions.add(character_name + "_TALK_BLOCKOUT")
    support_actions.extend(required_support_actions)
    missing_support_actions = required_support_actions - set(bpy.data.actions.keys())
    if missing_support_actions:
        errors.append("Missing %s actions: %s" % (character_name, ", ".join(sorted(missing_support_actions))))
    support_meshes = [
        obj for obj in bpy.data.objects
        if obj.type == "MESH"
        and any(mod.type == "ARMATURE" and mod.object == character_rig for mod in obj.modifiers)
    ]
    if len(support_meshes) < 15:
        errors.append("%s has fewer than 15 rig-bound meshes (found %d)" % (character_name, len(support_meshes)))
    if "root" not in character_rig.data.bones or "head" not in character_rig.data.bones:
        errors.append("%s rig is missing root/head bones" % character_name)

for action_name in support_actions:
    action = bpy.data.actions.get(action_name)
    if action is not None and not any(len(fc.keyframe_points) for fc in action.fcurves):
        errors.append("Supporting animation action has no keyframes: " + action_name)

for action_name in expected_actions:
    action = bpy.data.actions.get(action_name)
    if action is not None and not any(len(fc.keyframe_points) for fc in action.fcurves):
        errors.append("Animation action has no keyframes: " + action_name)

required_sets = {
    "SET_01_DIMAS_HOUSE_INTERIOR",
    "SET_02_SMA_CENDANA_ASRI",
    "SET_03_WARUNG_BU_TINI",
    "SET_04_POS_RONDA",
    "SET_05_TAMAN_KOMPLEKS",
}
missing_sets = required_sets - set(bpy.data.collections.keys())
if missing_sets:
    errors.append("Missing environment collections: " + ", ".join(sorted(missing_sets)))
else:
    for collection_name in required_sets:
        collection = bpy.data.collections[collection_name]
        if not any(obj.type == "MESH" for obj in collection.objects):
            errors.append("Environment collection has no mesh props: " + collection_name)


props_collection = bpy.data.collections.get("PROPS_EP002_UANG_JAJAN")
if props_collection is None:
    errors.append("Missing Episode 02 prop collection: PROPS_EP002_UANG_JAJAN")
else:
    required_props = {
        "EP002_SchoolBag_Main", "EP002_SchoolBag_FrontPocket",
        "EP002_Wallet_Body", "EP002_Banknote_00",
        "EP002_SchoolBook_00", "EP002_SmallToy_Ball",
        "EP001_Phone_Body", "EP001_Phone_Screen", "EP001_Sock_Left",
        "EP001_Sock_Right", "EP001_Folded_Uniform", "EP001_Bread",
        "EP001_Water_Bottle", "EP001_School_Bag",
    }
    missing_props = required_props - {obj.name for obj in props_collection.objects}
    if missing_props:
        errors.append("Missing Episode 02 props: " + ", ".join(sorted(missing_props)))

if errors:
    print("DIMAS SCENE VALIDATION FAILED")
    for error in errors:
        print("ERROR:", error)
    sys.exit(1)

print("DIMAS SCENE VALIDATION PASSED")
print("Validated actions:", ", ".join(sorted(expected_actions)))
print("Bound character meshes:", len(bound_meshes))
print("Rig bones:", len(rig.data.bones))
