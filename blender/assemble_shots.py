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

ENVIRONMENT_OFFSETS = {
    "SET_01_DIMAS_HOUSE_INTERIOR": 30,
    "SET_02_SMA_CENDANA_ASRI": 60,
    "SET_03_WARUNG_BU_TINI": 90,
    "SET_04_POS_RONDA": 120,
    "SET_05_TAMAN_KOMPLEKS": 150,
}

SUPPORTED_ACTIONS = {
    "DIMAS_IDLE_BREATHING",
    "DIMAS_WALK_BLOCKOUT",
    "DIMAS_RUN_BLOCKOUT",
    "DIMAS_JUMP_BLOCKOUT",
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
    rig = bpy.data.objects.get("DIMAS_ROOT_RIG")
    if rig is None or rig.type != "ARMATURE":
        fail("Scene is missing DIMAS_ROOT_RIG armature.")
    actions = {action.name for action in bpy.data.actions}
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
        if "dimas" not in shot["characters"]:
            fail("Shot %s references a character not rigged in this starter: %s" % (shot["id"], shot["characters"]))
        if shot["action"] not in SUPPORTED_ACTIONS or shot["action"] not in actions:
            fail("Shot %s references unavailable action %s." % (shot["id"], shot["action"]))
        environment = shot.get("environment_collection")
        if environment is not None and environment not in ENVIRONMENT_OFFSETS:
            fail("Shot %s references unknown environment collection %s." % (shot["id"], environment))
        camera = shot["camera"]
        for key in ("location", "rotation_euler_degrees", "lens"):
            if key not in camera:
                fail("Shot %s camera missing %s." % (shot["id"], key))
        if len(camera["location"]) != 3 or len(camera["rotation_euler_degrees"]) != 3 or camera["lens"] <= 0:
            fail("Shot %s has invalid camera settings." % shot["id"])
    return rig

def configure_shot(scene, rig, shot, fps, output_dir, render, preview_only=False):
    scene.render.fps = fps
    scene.render.resolution_percentage = 100
    if shot["aspect_ratio"] == "9:16":
        scene.render.resolution_x, scene.render.resolution_y = 540, 960
    else:
        scene.render.resolution_x, scene.render.resolution_y = 960, 540
    camera_data = bpy.data.cameras.get("Shot_Camera_Data")
    camera = bpy.data.objects.get("Shot_Camera")
    if camera is None:
        camera_data = bpy.data.cameras.new("Shot_Camera_Data")
        camera = bpy.data.objects.new("Shot_Camera", camera_data)
        scene.collection.objects.link(camera)
    environment = shot.get("environment_collection")
    offset = ENVIRONMENT_OFFSETS.get(environment, 0)
    # Keep one set visible per shot; character and camera remain in the scene root.
    for collection_name in ENVIRONMENT_OFFSETS:
        collection = bpy.data.collections.get(collection_name)
        if collection is not None:
            collection.hide_render = (collection_name != environment)
            collection.hide_viewport = (collection_name != environment)
    rig.location.x = offset
    camera.location = (shot["camera"]["location"][0] + offset, shot["camera"]["location"][1], shot["camera"]["location"][2])
    camera.rotation_euler = tuple(math.radians(v) for v in shot["camera"]["rotation_euler_degrees"])
    camera.data.lens = shot["camera"]["lens"]
    scene.camera = camera
    rig.animation_data_create()
    # Use an NLA strip so short action clips repeat to fill the shot duration.
    for old_track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(old_track)
    rig.animation_data.action = None
    action = bpy.data.actions[shot["action"]]
    track = rig.animation_data.nla_tracks.new()
    track.name = "SHOT_" + shot["id"]
    strip = track.strips.new(shot["action"], 1, action)
    action_length = max(1.0, action.frame_range[1] - action.frame_range[0])
    frame_count = max(1, int(round(shot["duration_seconds"] * fps)))
    strip.repeat = max(1.0, frame_count / action_length)
    scene.frame_start = 1
    scene.frame_end = frame_count
    scene.frame_set(1)
    if not render:
        return
    shot_dir = os.path.join(output_dir, shot["id"])
    os.makedirs(shot_dir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(shot_dir, "frame_")
    frames = [scene.frame_start] if preview_only else range(scene.frame_start, scene.frame_end + 1)
    for frame in frames:
        scene.frame_set(frame)
        scene.render.filepath = os.path.join(shot_dir, "frame_%04d.png" % frame)
        bpy.ops.render.render(write_still=True)

def main():
    args = arguments()
    manifest = load_manifest(args.manifest)
    rig = validate_shots(manifest)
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
        configure_shot(scene, rig, shot, manifest.get("fps", 24), output, True, args.preview_only)
        print("Rendered shot: %s" % shot["id"])
    print("Rendered shot previews to: %s" % output if args.preview_only else "Rendered shot sequences to: %s" % output)

if __name__ == "__main__":
    main()
