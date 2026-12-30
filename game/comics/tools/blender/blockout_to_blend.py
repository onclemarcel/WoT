"""Turn a block-out OBJ (from blockout.Scene.to_obj) into an editable .blend, with the scene's cameras, and render
clay and depth guides headless.

Run with Blender (5.x):
  blender -b --factory-startup --python-exit-code 1 -P tools/blender/blockout_to_blend.py -- \
      <scene.obj> <cameras.json> <out.blend> [render_dir [camera ...]]

- Each block-out object (house, barn, Bela, Rand...) comes in as its own Blender object, so it can be moved by hand.
  Re-exporting from the scene script overwrites the .blend: once you edit the .blend, treat it as the source.
- Cameras: one Blender camera per entry of cameras.json; "win" (a zoomed window of the frame) becomes a lens shift.
- Renders, if render_dir is given: <camera>-bl-clay.png (Workbench, flat clay colours) and <camera>-bl-depth.png
  (inverse depth, light = near, same mapping as blockout.render: 30 + 225 * disp ** 0.6, sky black).
"""
import json, math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
obj_p, cams_p, blend_p = (os.path.abspath(a) for a in argv[:3])
render_dir = os.path.abspath(argv[3]) if len(argv) > 3 else None
only = argv[4:]
cfg = json.load(open(cams_p))

# --- empty scene, import ----------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
bpy.ops.wm.obj_import(filepath=obj_p, forward_axis="Y", up_axis="Z")
geo = [o for o in sc.objects if o.type == "MESH"]
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4   # the .mtl holds sRGB clay colours
done = set()
for o in geo:
    for slot in o.material_slots:          # the .mtl colour drives the viewport and Workbench "material" colour
        m = slot.material
        if m and m.node_tree and m.name not in done:
            done.add(m.name)
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                c = bsdf.inputs["Base Color"].default_value
                rgba = (lin(c[0]), lin(c[1]), lin(c[2]), 1.0)
                bsdf.inputs["Base Color"].default_value = rgba; m.diffuse_color = rgba
print("imported %d objects" % len(geo))

# --- sun (same direction as the block-out shading) ------------------------------------------------
sd = Vector(cfg.get("sun", (0.6, -0.3, 0.5))).normalized()
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.rotation_euler = (-sd).to_track_quat("-Z", "Y").to_euler()    # a sun light shines along its -Z
sun.data.energy = 3.0

# --- cameras ----------------------------------------------------------------------------------------
def make_camera(name, c):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(cam)
    pos, tgt = Vector(c["pos"]), Vector(c["target"])
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    d = cam.data; d.sensor_fit = "HORIZONTAL"; d.sensor_width = 36.0
    W, H = c["size"]
    d.angle = math.radians(c["fov"]); d.clip_start = 0.5; d.clip_end = 6000
    if "win" in c:      # a zoomed window: narrower angle and a lens shift (shift is in units of the larger side)
        x0, y0, x1, y1 = c["win"]; k = (x1 - x0) / W
        d.lens = d.lens / k
        d.shift_x = ((x0 + x1) / 2 - W / 2) / (x1 - x0)
        d.shift_y = -((y0 + y1) / 2 - H / 2) / (x1 - x0)
        out = c.get("out", (x1 - x0, y1 - y0))
    else:
        out = (W, H)
    cam["out"] = list(out)
    return cam

cams = {n: make_camera(n, c) for n, c in cfg["cameras"].items()}
sc.camera = cams[next(iter(cams))]

# --- depth material: inverse depth from the camera's view distance, written raw -----------------------
def depth_material(zn, zf):
    m = bpy.data.materials.new("depth_guide")
    if bpy.app.version < (5, 0, 0): m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    cd = nt.nodes.new("ShaderNodeCameraData")
    def op(kind, a, b=None, v=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = kind
        for i, src in enumerate((a, b)):
            if src is None: n.inputs[i].default_value = v if v is not None else 0.0
            elif isinstance(src, (int, float)): n.inputs[i].default_value = src
            else: nt.links.new(src, n.inputs[i])
        return n.outputs[0]
    # cam-space depth (z), as blockout.render uses: View Z Depth
    inv = op("DIVIDE", 1.0, cd.outputs["View Z Depth"])
    disp = op("MULTIPLY", op("SUBTRACT", inv, 1.0 / zf), 1.0 / (1.0 / zn - 1.0 / zf))
    disp = op("MINIMUM", op("MAXIMUM", disp, 0.0), 1.0)
    val = op("ADD", op("MULTIPLY", op("POWER", disp, 0.6), 225.0 / 255.0), 30.0 / 255.0)
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(val, em.inputs["Color"])
    outn = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], outn.inputs["Surface"])
    return m

def depth_range(cam):
    """Near and far camera-space depth over the vertices inside the camera's frame (as blockout.render's zn, zfar)."""
    from bpy_extras.object_utils import world_to_camera_view
    zs = []
    for o in geo:
        mw = o.matrix_world
        for v in o.data.vertices:
            x, y, z = world_to_camera_view(sc, cam, mw @ v.co)
            if z > 0.5 and -0.02 <= x <= 1.02 and -0.02 <= y <= 1.02: zs.append(z)
    return min(zs), max(zs)

sc.view_settings.view_transform = "Standard"
bpy.ops.wm.save_as_mainfile(filepath=blend_p)
print("saved", blend_p)

if render_dir:
    os.makedirs(render_dir, exist_ok=True)
    for name, cam in cams.items():
        if only and name not in only: continue
        sc.camera = cam; w, h = cam["out"]
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
        sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
        # clay: Workbench, material colours, studio light
        sc.render.engine = "BLENDER_WORKBENCH"
        sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"
        sc.view_settings.view_transform = "Standard"
        sc.render.filepath = os.path.join(render_dir, f"{name}-bl-clay.png"); bpy.ops.render.render(write_still=True)
        # depth: every object overridden by the depth material, emission written raw
        zn, zf = depth_range(cam)
        eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in eng else "BLENDER_EEVEE_NEXT"
        sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"
        world = sc.world or bpy.data.worlds.new("world"); sc.world = world
        if bpy.app.version < (5, 0, 0): world.use_nodes = True
        if not world.node_tree: world.use_nodes = True
        world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
        vl = sc.view_layers[0]; vl.material_override = depth_material(zn, zf)
        sc.render.filepath = os.path.join(render_dir, f"{name}-bl-depth.png"); bpy.ops.render.render(write_still=True)
        vl.material_override = None; sc.view_settings.view_transform = "Standard"
        print("rendered", name, "near %.1f far %.1f" % (zn, zf))
