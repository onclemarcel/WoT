"""Pose an MPFB (MakeHuman for Blender) human's hand and export the hand as triangles, for the block-out renderer.

The body is MPFB's base mesh (CC0 assets) with its "default" rig, which has three bones per finger plus metacarpals.
Finger curls come from a JSON pose; the script exports the evaluated hand (and the end of the forearm) in the rig's
own space, with the finger joints, so tools/hand_place.py can move it into a scene and render it with blockout.render.

Run with Blender 5.x, MPFB installed (extension "mpfb" in the user_default repository):
  blender -b --python-exit-code 1 -P tools/blender/mpfb_hand.py   (not --factory-startup: it turns extensions off) -- <pose.json> <out.npz>

pose.json:
  {"side": "L",                                  # which hand
   "body": {"gender": 1.0, "age": 0.5, ...},     # MPFB macros (0..1), optional
   "bones": {"finger2-2": [x, y, z], ...},       # Euler degrees on the pose bones, without the ".L"/".R"
   "keep": 0.25}                                 # vertices kept: weight over this on a hand bone (or the forearm's end)
"""
import json, math, os, sys
import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
pose = json.load(open(argv[0])); out = os.path.abspath(argv[1])
S = pose.get("side", "L")

import importlib
mpfb = importlib.import_module("bl_ext.user_default.mpfb.services")
HumanService, TargetService = mpfb.HumanService, mpfb.TargetService

for ob in list(bpy.data.objects):   # the start-up scene's cube, camera and light
    bpy.data.objects.remove(ob, do_unlink=True)

macro = TargetService.get_default_macro_info_dict()
macro.update({k: v for k, v in pose.get("body", {}).items() if k != "race"})
macro["race"] = pose.get("body", {}).get("race", {"asian": 0.0, "caucasian": 1.0, "african": 0.0})
base = HumanService.create_human(macro_detail_dict=macro)
rig = HumanService.add_builtin_rig(base, "default")

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
for name, rot in pose.get("bones", {}).items():
    pb = rig.pose.bones.get(f"{name}.{S}")
    if pb is None:
        raise KeyError(f"no bone {name}.{S}")
    pb.rotation_mode = "XYZ"; pb.rotation_euler = [math.radians(v) for v in rot]
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()

# joints, in world space (the rig's object space: MPFB humans face -Y, Z up, metres)
M = rig.matrix_world
joints = {}
for pb in rig.pose.bones:
    if pb.name.endswith(f".{S}") and any(pb.name.startswith(p) for p in ("wrist", "metacarpal", "finger", "lowerarm")):
        joints[pb.name[:-2] + ".head"] = list(M @ pb.head); joints[pb.name[:-2] + ".tail"] = list(M @ pb.tail)

# the evaluated hand: every vertex weighted on a hand bone, triangles whose three corners are kept
dg = bpy.context.evaluated_depsgraph_get()
ev = base.evaluated_get(dg); me = ev.to_mesh()
groups = {vg.index: vg.name for vg in base.vertex_groups}
hand_bones = [g for g in groups.values() if g.endswith(f".{S}") and any(g.startswith(p) for p in ("wrist", "metacarpal", "finger"))]
fore = f"lowerarm02.{S}"
keep_w = pose.get("keep", 0.25)
vw = np.zeros(len(base.data.vertices)); vf = np.zeros(len(base.data.vertices)); body = np.zeros(len(base.data.vertices), bool)
for v in base.data.vertices:
    for g in v.groups:
        nm = groups.get(g.group)
        if nm in hand_bones: vw[v.index] += g.weight
        elif nm == fore: vf[v.index] += g.weight
        elif nm == "body": body[v.index] = True
keep = body & ((vw > keep_w) | (vf > 0.5))
co = np.array([tuple(ev.matrix_world @ v.co) for v in me.vertices])
me.calc_loop_triangles()
tris = np.array([t.vertices[:] for t in me.loop_triangles])
ok = keep[tris].all(1)
tris = tris[ok]
np.savez(out, verts=co, tris=tris, handw=vw, forew=vf,
         joints_names=np.array(list(joints.keys())), joints=np.array(list(joints.values())))
print(f"saved {out}: {len(tris)} triangles, {len(joints)} joints", flush=True)
