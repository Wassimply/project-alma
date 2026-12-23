"""Pictures of the finished files. Run after case.py: blender -b --factory-startup -P hardware/sensor-case/picture.py -- [closed] [open] [inside]"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Vector
import case as C, check as K

OUT, WANT = C.HERE, sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['closed', 'open', 'inside']
def paint(name, hex_, rough=.5, metal=0, alpha=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes['Principled BSDF']
    rgb = [(int(hex_[i:i+2], 16)/255)**2.2 for i in (1, 3, 5)]
    n.inputs['Base Color'].default_value = (*rgb, 1); n.inputs['Roughness'].default_value = rough; n.inputs['Metallic'].default_value = metal; n.inputs['Alpha'].default_value = alpha
    return m

def stage(lift, lid=True):
    C.empty(); scene = bpy.context.scene
    ink = dict(case=paint('case', '#c3cad6', .6), blue=paint('blue', '#2E3AE8', .45), steel=paint('steel', '#b9bec7', .3, .9), dark=paint('dark', '#2b303a', .5), green=paint('green', '#b9d94b', .2), floor=paint('floor', '#f4f6f9', .9))
    def show(ob, mat, up=0, smooth=True):
        ob.data.materials.clear(); ob.data.materials.append(mat); ob.data.transform(Matrix.Translation((0, 0, up)))
        if smooth: ob.data.shade_smooth(); bpy.context.view_layer.objects.active = ob; ob.data.set_sharp_from_angle(angle=math.radians(30))
    for name, (_, frames) in C.placed().items():
        if name == 'lid' and not lid: continue
        v, f = K.read(name)
        for m in frames:
            me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.transform(m); ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
            show(ob, ink['blue'] if name in ('strap', 'ring', 'knob') else ink['case'], {'lid': 2.0, 'strap': .62, 'ring': .62}.get(name, 0)*lift)
    for name, ob in K.stand_ins().items():
        if 'terminals' in name or not lid and ('lid' in name or name == 'bubble level'):
            bpy.data.objects.remove(ob, do_unlink=True); continue
        up = 2.35*lift if 'lid screw' in name else 2.0*lift if name == 'bubble level' else .8*lift if 'clamp screw' in name else .3*lift if name.endswith('element') else 0
        show(ob, ink['green'] if name == 'bubble level' else ink['dark'] if 'element' in name or 'gland' in name else ink['steel'], up)
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -20.4)); show(bpy.context.object, ink['floor'], 0, False)

def shoot(path, at, eye, wide, size=(1600, 1200)):
    s = bpy.context.scene; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = wide; cam.clip_end = 5000
    ob = bpy.data.objects.new('c', cam); s.collection.objects.link(ob); d = Vector(eye).normalized(); ob.location = Vector(at)+d*900
    ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler() if eye[0] or eye[1] else (0, 0, 0); s.camera = ob
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
    for loc, power, big in (((-420, -250, 520), 1.7, .35), ((500, -300, 300), .5, 1)):
        l = bpy.data.lights.new('l', 'SUN'); l.energy = power; l.angle = big; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.rotation_euler = Vector(loc).to_track_quat('Z', 'Y').to_euler()
    s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = size; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
    try:
        import addon_utils; addon_utils.enable('cycles'); s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = True
    except Exception: s.render.engine = 'BLENDER_EEVEE'
    s.render.filepath = str(path); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    if 'closed' in WANT: stage(0); shoot(OUT/'closed.jpg', (0, 6, 14), (-.55, -1, .75), 215)
    if 'open' in WANT: stage(48); shoot(OUT/'open.jpg', (0, 6, 62), (-.55, -1, .62), 262, (1400, 1500))
    if 'inside' in WANT: stage(0, lid=False); shoot(OUT/'inside.jpg', (0, 5, 20), (0, 0, 1), 180, (1400, 1200))
