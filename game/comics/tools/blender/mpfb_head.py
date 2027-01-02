"""Export an MPFB (MakeHuman for Blender) head as triangles, with a part label per triangle, for the block-out renderer.

Why: the block-out's egg head with a nose blob had no eyes, mouth or ear; in panel 5 the painting model took the nose
for an ear and turned the face the other way. A real head gives the eye sockets, the brow, the mouth and the ears,
and (tools/head_place.py) a hair cap that follows the skull.

Run with Blender 5.x, MPFB installed (see mpfb_hand.py):
  blender -b --python-exit-code 1 -P tools/blender/mpfb_head.py -- <pose.json> <out.npz>

pose.json: {"body": {"gender": 1.0, "age": 0.39, ...},    # MPFB macros (0..1), optional
            "bones": {"jaw": [8, 0, 0], ...}}               # an expression: Euler degrees on face bones, optional
The npz: verts (rig space: faces -Y, Z up, metres), tris, part per triangle (0 skin, 1 lips, 2 eye, 3 ear), joints.
Kept: the body's vertices weighted over 0.5 on the head, the jaw, the upper neck and the face bones, and the two eyes
(MPFB's eye helpers: their surface is the eyeball, drawn dark).
"""
import json, os, sys
import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
pose = json.load(open(argv[0])); out = os.path.abspath(argv[1])

import importlib
mpfb = importlib.import_module("bl_ext.user_default.mpfb.services")
HumanService, TargetService = mpfb.HumanService, mpfb.TargetService
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
macro = TargetService.get_default_macro_info_dict()
macro.update({k: v for k, v in pose.get("body", {}).items() if k != "race"})
macro["race"] = pose.get("body", {}).get("race", {"asian": 0.0, "caucasian": 1.0, "african": 0.0})
base = HumanService.create_human(macro_detail_dict=macro)
rig = HumanService.add_builtin_rig(base, "default")
# an expression: Euler degrees on the face's pose bones ("bones": {"jaw": [8, 0, 0], "orbicularis03.L": [...]})
if pose.get("bones"):
    import math
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for name, rot in pose["bones"].items():
        pb = rig.pose.bones.get(name)
        if pb is None: raise KeyError(f"no bone {name}")
        pb.rotation_mode = "XYZ"; pb.rotation_euler = [math.radians(v) for v in rot]
    bpy.ops.object.mode_set(mode="OBJECT")
for mod in base.modifiers:        # MPFB's "Hide helpers" mask off: it drops the eyes, and the evaluated mesh's vertex
    if mod.type == "MASK":        # indices would no longer be the base mesh's
        mod.show_viewport = False
bpy.context.view_layer.update()

M = rig.matrix_world
BODY = ("root", "pelvis", "upperleg", "lowerleg", "foot", "toe", "spine", "breast", "clavicle", "shoulder", "upperarm",
        "lowerarm", "wrist", "metacarpal", "finger", "neck01")
head_bones = [b.name for b in rig.pose.bones if not b.name.startswith(BODY)]
joints = {}
for pb in rig.pose.bones:
    if pb.name in head_bones or pb.name.startswith("neck"):
        joints[pb.name + ".head"] = list(M @ pb.head); joints[pb.name + ".tail"] = list(M @ pb.tail)

dg = bpy.context.evaluated_depsgraph_get()
ev = base.evaluated_get(dg); me = ev.to_mesh()
groups = {vg.index: vg.name for vg in base.vertex_groups}
hb = set(head_bones)
n = len(base.data.vertices)
hw = np.zeros(n); body = np.zeros(n, bool); eye = np.zeros(n, bool); lips = np.zeros(n); ears = np.zeros(n)
for v in base.data.vertices:
    for g in v.groups:
        nm = groups.get(g.group)
        if nm in hb or nm in ("neck02", "neck03"): hw[v.index] += g.weight
        elif nm == "body": body[v.index] = True
        elif nm in ("helper-l-eye", "helper-r-eye") and g.weight > 0.5: eye[v.index] = True
        elif nm == "lips": lips[v.index] = g.weight
        elif nm == "ears": ears[v.index] = g.weight
keep = (body & (hw > 0.5)) | eye
co = np.array([tuple(ev.matrix_world @ v.co) for v in me.vertices])
me.calc_loop_triangles()
tris = np.array([t.vertices[:] for t in me.loop_triangles])
tris = tris[keep[tris].all(1)]
part = np.zeros(len(tris), np.int8)
part[(lips[tris] > 0.5).all(1)] = 1
part[(ears[tris] > 0.5).all(1)] = 3
part[eye[tris].all(1)] = 2
np.savez(out, verts=co, tris=tris, part=part,
         joints_names=np.array(list(joints.keys())), joints=np.array(list(joints.values())))
print(f"saved {out}: {len(tris)} triangles ({(part == 1).sum()} lips, {(part == 2).sum()} eyes, {(part == 3).sum()} ears)", flush=True)
