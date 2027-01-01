"""Helpers for a Blender script. Start: blender -b -P my_scene.py
   import sys; sys.path.insert(0, '<skill>/scripts'); from scene_tools import *"""
import bpy, glob, math, os
from mathutils import Vector as V

def new_scene(w=1920, h=1080, samples=128, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    for k in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try: p.compute_device_type = k
        except TypeError: continue
        p.get_devices()
        if any(d.type == k for d in p.devices):
            for d in p.devices: d.use = d.type == k
            s.cycles.device = 'GPU'; break
    s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True
    s.render.resolution_x, s.render.resolution_y, s.render.fps = w, h, fps
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    return s

def sky_photo(path, strength=1.0, turn=0.0, visible=True):
    """A real photo of a place: it is the background and it is the light."""
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    c, m, e = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexEnvironment')
    e.image = bpy.data.images.load(os.path.abspath(path)); m.inputs['Rotation'].default_value[2] = math.radians(turn)
    l.new(c.outputs['Generated'], m.inputs[0]); l.new(m.outputs[0], e.inputs[0]); l.new(e.outputs[0], n['Background'].inputs[0])
    n['Background'].inputs[1].default_value = strength; w.cycles_visibility.camera = visible

def bring(path, at=(0, 0, 0), turn=0.0, size=None):
    """Import a scanned model (folder or .gltf / .glb) and stand it on the ground at `at`. Returns an empty that moves all of it."""
    if os.path.isdir(path): path = (glob.glob(path + '/*.gltf') + glob.glob(path + '/*.glb'))[0]
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(path)); new = [o for o in bpy.data.objects if o not in old]
    bpy.context.view_layer.update(); lo, hi = box(new)
    root = bpy.data.objects.new(os.path.basename(path), None); bpy.context.scene.collection.objects.link(root)
    root.location = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z); bpy.context.view_layer.update()
    for o in new:
        if o.parent is None: m = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted(); o.matrix_world = m
    if size: root.scale = (size / max(hi - lo),) * 3
    root.location = at; root.rotation_euler[2] = math.radians(turn); print('brought', root.name, 'size in metres', [round(v, 3) for v in hi - lo]); return root

def box(objs):
    p = [o.matrix_world @ V(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    return V([min(v[i] for v in p) for i in range(3)]), V([max(v[i] for v in p) for i in range(3)])

def ground(folder, size=20.0, tile=2.0, depth=0.03, cuts=600):
    """A flat piece of scanned ground with real height."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=cuts, y_subdivisions=cuts, size=size); o = bpy.context.object; o.data.materials.append(surface(folder, tile))
    h = glob.glob(folder + '/Displacement.*')
    if h:
        t = bpy.data.textures.new('h', 'IMAGE'); t.image = bpy.data.images.load(os.path.abspath(h[0])); t.image.colorspace_settings.name = 'Non-Color'
        uv = o.data.uv_layers.active.data
        for d in uv: d.uv = d.uv * (size / tile)
        m = o.modifiers.new('h', 'DISPLACE'); m.texture = t; m.texture_coords = 'UV'; m.strength = depth
    for p in o.data.polygons: p.use_smooth = True
    return o

def surface(folder, tile=1.0, wall=None):
    """Scanned surface, `tile` metres wide. For a wall: wall='x' if it runs along x, wall='y' if it runs along y."""
    m = bpy.data.materials.new(os.path.basename(folder)); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    g, mp = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tile,) * 3
    sp, co = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeCombineXYZ'); l.new(g.outputs['Position'], sp.inputs[0]); u, v = {'x': (0, 2), 'y': (1, 2)}.get(wall, (0, 1)); l.new(sp.outputs[u], co.inputs[0]); l.new(sp.outputs[v], co.inputs[1]); l.new(co.outputs[0], mp.inputs[0])
    for name, sock in (('Diffuse', 'Base Color'), ('Rough', 'Roughness'), ('nor_gl', 'Normal')):
        f = glob.glob(f'{folder}/{name}.*')
        if not f: continue
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f[0])); l.new(mp.outputs[0], t.inputs[0])
        if name != 'Diffuse': t.image.colorspace_settings.name = 'Non-Color'
        if name == 'nor_gl': k = n.new('ShaderNodeNormalMap'); l.new(t.outputs[0], k.inputs['Color']); l.new(k.outputs[0], b.inputs[sock])
        else: l.new(t.outputs[0], b.inputs[sock])
    return m

def light(kind, at, look, power, colour=(1, 1, 1), size=.1):
    d = bpy.data.lights.new('light', kind); d.energy = power; d.color = colour
    if kind == 'AREA': d.size = size
    elif kind != 'SUN': d.shadow_soft_size = size
    o = bpy.data.objects.new('light', d); o.location = at; o.rotation_euler = (V(look) - V(at)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o

def camera(at, look, lens=50, focus=None, fstop=2.8):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); o.location = at; o.rotation_euler = (V(look) - V(at)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens
    if focus is not None: c.dof.use_dof = True; c.dof.focus_distance = (V(focus) - V(at)).length; c.dof.aperture_fstop = fstop
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o

def picture(path):
    bpy.context.scene.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)

def _px(path):
    import numpy as np
    i = bpy.data.images.load(os.path.abspath(path)); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)

def _save(a, path):
    h, w = a.shape[:2]; i = bpy.data.images.new('out', w, h); i.pixels.foreach_set(a.astype('float32').ravel()); i.filepath_raw = os.path.abspath(path); i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)

def side_by_side(a, b, out):
    """Old picture left, new picture right. Both must have the same size."""
    import numpy as np
    a, b = _px(a), _px(b); _save(np.concatenate([a, np.ones((a.shape[0], 8, 4), np.float32), b], 1), out)

def lens_look(path, out, glow=.5, grain=.012):
    """What a real lens and sensor add: a glow around small bright lamps, and fine grain (none on the lamp itself)."""
    import numpy as np
    a = _px(path); c = a[..., :3]; h, w = c.shape[:2]; lum = c.max(2)
    def blur(x, r):
        for ax in (0, 1):
            for _ in range(3):
                p = np.concatenate([np.repeat(np.take(x, [0], ax), r + 1, ax), x, np.repeat(np.take(x, [-1], ax), r, ax)], ax); s = np.cumsum(p, ax, dtype=np.float64); n = x.shape[ax]
                x = (np.take(s, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(s, range(0, n), ax)) / (2 * r + 1)
        return x
    hot = c * np.clip((lum - .88) / .12, 0, 1)[..., None]; hot = hot * np.clip(1 - blur((lum > .9).astype(np.float32), w // 24) * 5, 0, 1)[..., None]
    g = sum(blur(hot, max(1, w // k)) for k in (500, 150, 50)) * glow; c = 1 - (1 - c) * (1 - np.clip(g, 0, 1))
    c = c + np.random.default_rng(1).normal(size=(h, w, 1)) * grain * (.4 + np.sqrt(np.clip(lum, 0, 1)))[..., None] * np.clip(1.15 - lum, 0, 1)[..., None]
    a[..., :3] = np.clip(c, 0, 1); _save(a, out)
