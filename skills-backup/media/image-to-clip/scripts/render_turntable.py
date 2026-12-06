# Blender turntable render: GLB -> MP4 หมุน 360 องศา
# ใช้: blender -b --python render_turntable.py -- <glb> <out.mp4> [frames]
import bpy, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
glb_path, out_mp4 = argv[0], argv[1]
frames = int(argv[2]) if len(argv) > 2 else 96

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb_path)

objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mins = Vector((1e9,) * 3); maxs = Vector((-1e9,) * 3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
center = (mins + maxs) / 2
size = max((maxs - mins).length, 0.001)
print("mesh size:", size)

for o in bpy.context.scene.objects:
    if o.parent is None:
        o.location.x -= center.x
        o.location.y -= center.y
        o.location.z -= mins.z

# พื้นหลัง teal ตรงแบรนด์
w = bpy.data.worlds.new("W"); w.use_nodes = True
bpy.context.scene.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.32, 0.30, 1)

bpy.ops.mesh.primitive_plane_add(size=size * 12, location=(0, 0, -0.001 * size))
plane = bpy.context.object
m = bpy.data.materials.new("ground"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.9, 0.88, 1)
plane.data.materials.append(m)

sun = bpy.data.lights.new("sun", 'SUN'); sun.energy = 4
so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(30))
key = bpy.data.lights.new("key", 'AREA'); key.energy = size * 3000; key.size = size * 2
ko = bpy.data.objects.new("key", key); bpy.context.collection.objects.link(ko)
ko.location = (size * 1.5, -size * 1.5, size * 2)

cam = bpy.data.cameras.new("cam"); cam.lens = 50
co = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(co)
bpy.context.scene.camera = co
R = size * 2.4
scene = bpy.context.scene
scene.frame_start = 0; scene.frame_end = frames - 1; scene.render.fps = 24
for f in range(frames):
    a = 2 * math.pi * f / frames
    co.location = (R * math.cos(a), R * math.sin(a), size * 0.9)
    d = Vector((0, 0, size * 0.35)) - co.location
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    co.keyframe_insert(data_path="location", frame=f)
    co.keyframe_insert(data_path="rotation_euler", frame=f)

scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'CUDA'
prefs.get_devices()
for dev in prefs.devices:
    dev.use = (dev.type == 'CUDA')
scene.cycles.device = 'GPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = out_mp4
print("START RENDER", frames, "frames")
bpy.ops.render.render(animation=True)
print("DONE", out_mp4)
