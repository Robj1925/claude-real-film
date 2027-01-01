#!/usr/bin/env python3
"""Compare each picture of a clip with the next one and show jumps. Needs only Blender's own Python:
blender -b -P compare_frames.py -- <folder with PNG files>"""
import glob, os, sys
try: import bpy, numpy as np
except ImportError:
    import subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    b = os.environ.get('BLENDER') or '/Applications/Blender.app/Contents/MacOS/Blender'
    b = b if os.path.exists(b) else 'blender'; r = subprocess.run([b, '-b', '-P', __file__, '--', *sys.argv[1:]], capture_output=True, text=True).stdout
    print('\n'.join(l[3:] for l in r.splitlines() if l.startswith('>> '))); sys.exit()
f = sorted(glob.glob(sys.argv[-1] + '/*.png')); old = None; d = []
for p in f:
    i = bpy.data.images.load(p); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::4, ::4, :3]; bpy.data.images.remove(i)
    if old is not None: d.append(float(np.abs(a - old).mean()))
    old = a
d = np.array(d)
for i, v in enumerate(d):
    near = np.median(d[max(0, i - 4):i + 5]); bad = v > 2.2 * near + .002
    print('>>', os.path.basename(f[i + 1]), '#' * int(1 + 60 * v / d.max()), 'JUMP' if bad else '')
