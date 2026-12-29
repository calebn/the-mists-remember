"""Describe the posed campaign rig in the actual camera, before illustration."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Studio/tools"))
from series import staging_rules


def describe(scene, rig):
    camera = scene.camera

    def project(point):
        xy = world_to_camera_view(scene, camera, point)
        return [round(100 * xy.x, 1), round(100 * (1 - xy.y), 1)]

    def axis(name):
        bone = rig.pose.bones[name]
        center = rig.matrix_world @ ((bone.head + bone.tail) / 2)
        # Party meshes face local -Y at rest. Remove the bone's bind orientation.
        deform = rig.matrix_world @ bone.matrix @ bone.bone.matrix_local.inverted()
        front = (deform.to_3x3() @ Vector((0, -1, 0))).normalized()
        ray = center - camera.matrix_world.translation
        if camera.data.type == "ORTHO":
            ray = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        x, y = project(center)
        u, v = project(center + front * 0.2)
        dx, dy = u - x, v - y
        depth = front.dot(ray.normalized())
        view = "toward camera" if depth < -0.7 else "away from camera" if depth > 0.7 else "profile"
        return dict(view=view, screen_vector=[round(dx, 1), round(dy, 1)],
                    facing="depth" if abs(dx) < 0.5 else "left" if dx < 0 else "right")

    bones = rig.pose.bones
    aliases = {
        "Hips": ("Hips", "pelvis", "root"),
        "Chest": ("Chest", "spine03", "spine02", "spine01"),
        "Head": ("Head", "head"),
    }
    axes = {}
    for label, candidates in aliases.items():
        name = next((name for name in candidates if name in bones), None)
        if name is None:
            raise ValueError(f"{rig.name}: missing {label} bone (expected one of {candidates})")
        axes[label] = axis(name)
    segments = {}
    for bone in bones:
        if bone.name == "Root":
            continue
        segments[bone.name] = {
            "start": project(rig.matrix_world @ bone.head),
            "end": project(rig.matrix_world @ bone.tail),
        }
    return {
        "axes": axes,
        "segments": segments,
        "bone_constraints": sum(len(b.constraints) for b in bones),
        "check": "Bone endpoints are not skin surfaces. Check neck, fingers, clothing and contact geometry in both views. Flag any missing controls or proxies.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blend", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--actors", nargs="+", help="Canonical actor names for scenes without shot notes")
    args = parser.parse_args()
    if args.output.suffix != ".json" or args.output.exists():
        parser.error("Choose a new .json output path")
    bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()), load_ui=False)
    scene = bpy.context.scene
    if scene.camera is None or scene.camera.type != "CAMERA":
        parser.error("Scene has no active camera")
    if args.actors is not None:
        cast = [name.removeprefix("MPFB_") for name in args.actors]
    else:
        try:
            notes_cast = json.loads(scene["shot_notes"])["cast"]
            if not isinstance(notes_cast, dict) or not all(isinstance(name, str) and name for name in notes_cast):
                raise ValueError("cast must be an object with nonempty actor names")
            cast = [name for name in notes_cast if name not in staging_rules.NON_BIPEDS]
        except (KeyError, TypeError, ValueError) as exc:
            parser.error(f"Missing or invalid shot_notes cast; provide --actors: {exc}")
    if any(not name for name in cast) or len(set(cast)) != len(cast):
        parser.error("Provide a nonempty list of distinct actors")
    rigs = {}
    for name in cast:
        candidates = [obj for obj in scene.objects
                      if obj.type == "ARMATURE" and obj.name in (name, f"MPFB_{name}")]
        if len(candidates) != 1:
            parser.error(f"Actor {name!r} has {len(candidates)} matching armatures; expected exactly one")
        rigs[name] = candidates[0]
    if len({obj.name for obj in rigs.values()}) != len(rigs):
        parser.error("Actor names resolve to the same armature")
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    result = {
        "blend_sha256": hashlib.sha256(args.blend.read_bytes()).hexdigest(),
        "camera": scene.camera.name,
        "coordinates": "Percent of frame from top left. Positive x right, positive y down. Cropped joints can lie outside the frame.",
        "instruction": "Preserve facing and joint placement. Check each contact visually. Reblock any new turn, reach or grip before drawing.",
        "actors": {name: describe(scene, rig.evaluated_get(graph))
                   for name, rig in rigs.items()},
    }
    with args.output.open("x") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    for actor, record in result["actors"].items():
        print(actor, ", ".join(f"{k} {v['facing']} ({v['view']})" for k, v in record["axes"].items()))


if __name__ == "__main__":
    main()
