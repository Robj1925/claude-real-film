#!/usr/bin/env python3
"""Find Blender, read the computer, time one small picture. Prints an honest guess for one night (8 hours)."""
import os, platform, re, shutil, subprocess, sys, tempfile, time

def sh(*a):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception: return ''

def blender():
    c = [os.environ.get('BLENDER'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender', os.path.expanduser('~/Applications/Blender.app/Contents/MacOS/Blender')]
    base = r'C:\Program Files\Blender Foundation'
    if os.path.isdir(base): c += [os.path.join(base, d, 'blender.exe') for d in sorted(os.listdir(base), reverse=True)]
    return next((x for x in c if x and os.path.exists(x)), None)

TEST = '''
import bpy,time,json
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES'
p=bpy.context.preferences.addons['cycles'].preferences;kind='CPU'
for k in('OPTIX','CUDA','METAL','HIP','ONEAPI'):
    try:p.compute_device_type=k
    except TypeError:continue
    p.get_devices();d=[x for x in p.devices if x.type==k]
    if d:
        kind=k;S.cycles.device='GPU'
        for x in p.devices:x.use=x.type==k
        break
bpy.ops.mesh.primitive_plane_add(size=40)
for i in range(60):bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=.45,location=(i%10-5,i//10-3,.45))
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.location=(9,-9,6);c.rotation_euler=(1.1,0,.785);S.collection.objects.link(c);S.camera=c
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.9,1)
S.cycles.samples=64;S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.filepath=OUT
bpy.ops.render.render(write_still=True);t=time.time();bpy.ops.render.render(write_still=True);print('TEST',kind,round(time.time()-t,1))
'''

b = blender()
print('Computer :', sh('sysctl', '-n', 'hw.model') or platform.node().split('.')[0] and platform.system(), '|', sh('sysctl', '-n', 'machdep.cpu.brand_string') or platform.processor())
if sys.platform == 'darwin':
    print('Memory   :', int(sh('sysctl', '-n', 'hw.memsize') or 0) // 2**30, 'GB')
    m = re.search(r'Total Number of Cores: (\d+)', sh('system_profiler', 'SPDisplaysDataType')); print('Graphics :', m[1] + ' cores' if m else 'unknown')
elif os.path.exists('/proc/meminfo'):
    print('Memory   :', int(open('/proc/meminfo').readline().split()[1]) // 2**20, 'GB'); print('Graphics :', sh('nvidia-smi', '--query-gpu=name', '--format=csv,noheader') or 'unknown')
else: print('Graphics :', sh('nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader') or 'unknown')
print('Free disk:', shutil.disk_usage(os.path.expanduser('~')).free // 2**30, 'GB')
if not b: sys.exit('Blender  : not found. It is free: https://www.blender.org/download/')
print('Blender  :', sh(b, '--version').splitlines()[0], '|', b)
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, 't.py'); open(f, 'w').write(TEST.replace('OUT', repr(os.path.join(d, 'x.png'))))
    r = re.search(r'TEST (\w+) ([\d.]+)', subprocess.run([b, '-b', '-P', f], capture_output=True, text=True).stdout)
if r:
    t = float(r[2]); print(f'Test     : {t} s for one simple Full HD picture on {r[1]}')
    for n, k in (('simple scene', 1), ('normal scene', 5), ('heavy scene', 15)): print(f'One night: {n}: about {8*3600/(t*k)/24:.0f} s of film (24 pictures a second)')
else: print('Test     : the test picture failed')
