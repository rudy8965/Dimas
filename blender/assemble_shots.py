"""Validate or render shot frame sequences from a DIMAS episode JSON manifest.

Run from Blender:
blender --background dimas_starter_scene.blend --python blender/assemble_shots.py -- --manifest episodes/EP001_shots.json --validate-only
Add --render to render PNG sequences (one directory per shot).
"""
import bpy
import json
import math
import os
import sys
import argparse
from mathutils import Vector

ENVIRONMENT_OFFSETS = {
    "SET_01_DIMAS_HOUSE_INTERIOR": 30,
    "SET_02_SMA_CENDANA_ASRI": 60,
    "SET_03_WARUNG_BU_TINI": 90,
    "SET_04_POS_RONDA": 120,
    "SET_05_TAMAN_KOMPLEKS": 150,
}

CHARACTER_RIGS = {
    "dimas": ("DIMAS_ROOT_RIG", "DIMAS_ROOT", 0.0),
    "raka": ("RAKA_ROOT_RIG", "RAKA_ROOT", 1.45),
    "ibu_sri": ("IBU_SRI_ROOT_RIG", "IBU_SRI_ROOT", 1.55),
    "bu_tini": ("BU_TINI_ROOT_RIG", "BU_TINI_ROOT", 1.7),
    "budi": ("BUDI_ROOT_RIG", "BUDI_ROOT", 1.9),
    "dina": ("DINA_ROOT_RIG", "DINA_ROOT", 2.1),
    "pak_joko": ("PAK_JOKO_ROOT_RIG", "PAK_JOKO_ROOT", 2.3),
}
DEFAULT_ACTIONS = {
    "dimas": "DIMAS_IDLE_BREATHING",
    "raka": "RAKA_IDLE_BREATHING",
    "ibu_sri": "IBU_SRI_IDLE_BREATHING",
    "bu_tini": "BU_TINI_IDLE_BREATHING",
    "budi": "BUDI_IDLE_BREATHING",
    "dina": "DINA_IDLE_BREATHING",
    "pak_joko": "PAK_JOKO_IDLE_BREATHING",
}

def arguments():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", default="renders")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--preview-only", action="store_true", help="Render only the first frame of each shot for a quick pipeline smoke test.")
    return parser.parse_args(argv)

def fail(message):
    raise RuntimeError(message)

def load_manifest(path):
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or not isinstance(data.get("shots"), list) or not data["shots"]:
        fail("Manifest must be an object containing a non-empty shots array.")
    if not data.get("episode_id") or not data.get("title"):
        fail("episode_id and title are required.")
    fps = data.get("fps", 24)
    if not isinstance(fps, int) or fps <= 0:
        fail("fps must be a positive integer.")
    return data

def validate_shots(data):
    rigs = {}
    actions = set(bpy.data.actions.keys())
    for character_id, (rig_name, root_name, _) in CHARACTER_RIGS.items():
        rig = bpy.data.objects.get(rig_name)
        root = bpy.data.objects.get(root_name)
        if rig is not None and rig.type == "ARMATURE" and root is not None:
            rigs[character_id] = (rig, root)
    if "dimas" not in rigs:
        fail("Scene is missing DIMAS_ROOT and DIMAS_ROOT_RIG.")
    seen = set()
    for index, shot in enumerate(data["shots"], 1):
        required = ("id", "duration_seconds", "aspect_ratio", "location", "characters", "action", "camera")
        missing = [key for key in required if key not in shot]
        if missing:
            fail("Shot %d missing fields: %s" % (index, ", ".join(missing)))
        if shot["id"] in seen:
            fail("Duplicate shot id: %s" % shot["id"])
        seen.add(shot["id"])
        if not isinstance(shot["duration_seconds"], (int, float)) or shot["duration_seconds"] <= 0:
            fail("Shot %s duration_seconds must be positive." % shot["id"])
        if shot["aspect_ratio"] not in ("9:16", "16:9"):
            fail("Shot %s has unsupported aspect_ratio." % shot["id"])
        if not isinstance(shot["characters"], list) or "dimas" not in shot["characters"]:
            fail("Shot %s must include dimas in characters." % shot["id"])
        for character_id in shot["characters"]:
            if character_id not in CHARACTER_RIGS or character_id not in rigs:
                fail("Shot %s references unavailable character rig: %s" % (shot["id"], character_id))
        requested = dict(shot.get("character_actions", {}))
        requested["dimas"] = shot["action"]
        for character_id in shot["characters"]:
            action_name = requested.get(character_id, DEFAULT_ACTIONS[character_id])
            if action_name not in actions:
                fail("Shot %s references unavailable action %s for %s." % (shot["id"], action_name, character_id))
        prop_names = set(shot.get("props", []))
        prop_collection = bpy.data.collections.get("PROPS_EP002_UANG_JAJAN")
        available_props = {obj.name for obj in prop_collection.objects} if prop_collection else set()
        missing_props = prop_names - available_props
        if missing_props:
            fail("Shot %s references unavailable props: %s" % (shot["id"], ", ".join(sorted(missing_props))))
        environment = shot.get("environment_collection")
        if environment is not None and environment not in ENVIRONMENT_OFFSETS:
            fail("Shot %s references unknown environment collection %s." % (shot["id"], environment))
        camera = shot["camera"]
        for key in ("location", "rotation_euler_degrees", "lens"):
            if key not in camera:
                fail("Shot %s camera missing %s." % (shot["id"], key))
        if len(camera["location"]) != 3 or len(camera["rotation_euler_degrees"]) != 3 or camera["lens"] <= 0:
            fail("Shot %s has invalid camera settings." % shot["id"])
    return rigs

def configure_shot(scene, rigs, shot, fps, output_dir, render, preview_only=False):
    scene.render.fps = fps
    scene.render.resolution_percentage = 100
    if shot["aspect_ratio"] == "9:16":
        scene.render.resolution_x, scene.render.resolution_y = ((540, 960) if preview_only else (1080, 1920))
    else:
        scene.render.resolution_x, scene.render.resolution_y = ((960, 540) if preview_only else (1920, 1080))
    camera = bpy.data.objects.get("Shot_Camera")
    if camera is None:
        camera_data = bpy.data.cameras.new("Shot_Camera_Data")
        camera = bpy.data.objects.new("Shot_Camera", camera_data)
        scene.collection.objects.link(camera)
    environment = shot.get("environment_collection")
    offset = ENVIRONMENT_OFFSETS.get(environment, 0)
    for collection_name in ENVIRONMENT_OFFSETS:
        collection = bpy.data.collections.get(collection_name)
        if collection is not None:
            collection.hide_render = (collection_name != environment)
            collection.hide_viewport = (collection_name != environment)
    props_collection = bpy.data.collections.get("PROPS_EP002_UANG_JAJAN")
    active_props = set(shot.get("props", []))
    if props_collection is not None:
        props_collection.hide_render = not bool(active_props)
        props_collection.hide_viewport = not bool(active_props)
        # Props are authored at the house set origin (x=30); move to this set.
        delta = offset - 30
        for prop in props_collection.objects:
            if "base_x" not in prop:
                prop["base_x"] = prop.location.x
            prop.location.x = float(prop["base_x"]) + delta
            prop.hide_render = prop.name not in active_props
            prop.hide_viewport = prop.name not in active_props
    active = set(shot["characters"])
    for extra_name in ("BIMO", "RENO", "NISA"):
        extra_collection = bpy.data.collections.get("CHARACTER_" + extra_name)
        if extra_collection is not None:
            extra_collection.hide_render = extra_name.lower() not in active
            extra_collection.hide_viewport = extra_name.lower() not in active
    requested = dict(shot.get("character_actions", {}))
    requested["dimas"] = shot["action"]
    for character_id, (rig_name, root_name, relative_x) in CHARACTER_RIGS.items():
        pair = rigs.get(character_id)
        collection = bpy.data.collections.get("CHARACTER_" + character_id.upper())
        if collection is not None:
            collection.hide_render = character_id not in active
            collection.hide_viewport = character_id not in active
        if pair is None:
            continue
        rig, root = pair
        if character_id == "dimas":
            root.location.x = offset
            rig.location.x = 0.0
        else:
            root.location.x = offset + relative_x
        if character_id not in active:
            continue
        action_name = requested.get(character_id, DEFAULT_ACTIONS[character_id])
        rig.animation_data_create()
        for old_track in list(rig.animation_data.nla_tracks):
            rig.animation_data.nla_tracks.remove(old_track)
        rig.animation_data.action = None
        action = bpy.data.actions[action_name]
        track = rig.animation_data.nla_tracks.new()
        track.name = "SHOT_" + shot["id"] + "_" + character_id.upper()
        strip = track.strips.new(action_name, 1, action)
        action_length = max(1.0, action.frame_range[1] - action.frame_range[0])
        frame_count = max(1, int(round(shot["duration_seconds"] * fps)))
        strip.repeat = max(1.0, frame_count / action_length)
    camera.location = (shot["camera"]["location"][0] + offset, shot["camera"]["location"][1], shot["camera"]["location"][2])
    # Aim the camera at the active set's story center instead of relying on
    # brittle hand-entered Euler angles. target coordinates are set-local.
    target_local = shot["camera"].get("target", [0.0, 0.0, 1.6])
    target_world = Vector((float(target_local[0]) + offset, float(target_local[1]), float(target_local[2])))
    camera.rotation_euler = (target_world - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = shot["camera"]["lens"]
    scene.camera = camera
    frame_count = max(1, int(round(shot["duration_seconds"] * fps)))
    scene.frame_start, scene.frame_end = 1, frame_count
    scene.frame_set(1)
    if not render:
        return
    shot_dir = os.path.join(output_dir, shot["id"])
    os.makedirs(shot_dir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    frames = [1] if preview_only else range(1, frame_count + 1)
    for frame in frames:
        scene.frame_set(frame)
        scene.render.filepath = os.path.join(shot_dir, "frame_%04d.png" % frame)
        bpy.ops.render.render(write_still=True)

def main():
    args = arguments()
    manifest = load_manifest(args.manifest)
    rigs = validate_shots(manifest)
    print("DIMAS_SHOT_MANIFEST_VALID: %s (%d shots)" % (manifest["episode_id"], len(manifest["shots"])))
    if args.validate_only:
        return
    if not args.render:
        print("Validation only. Pass --render to create PNG sequences.")
        return
    output = os.path.abspath(args.output)
    os.makedirs(output, exist_ok=True)
    scene = bpy.context.scene
    for shot in manifest["shots"]:
        configure_shot(scene, rigs, shot, manifest.get("fps", 24), output, True, args.preview_only)
        print("Rendered shot: %s" % shot["id"])
    print("Rendered shot previews to: %s" % output if args.preview_only else "Rendered shot sequences to: %s" % output)

if __name__ == "__main__":
    main()
