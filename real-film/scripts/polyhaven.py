#!/usr/bin/env python3
"""Search and download free (CC0) scans from Poly Haven. No key, no login.
polyhaven.py search "old lantern" --type models
polyhaven.py get wooden_lantern_01 --res 2k --to assets"""
import argparse, json, os, urllib.request as u
H = {'User-Agent': 'real-film-skill/1.0'}
def j(p): return json.load(u.urlopen(u.Request('https://api.polyhaven.com/' + p, headers=H), timeout=60))
def save(url, to):
    os.makedirs(os.path.dirname(to), exist_ok=True)
    if not os.path.exists(to): open(to, 'wb').write(u.urlopen(u.Request(url, headers=H), timeout=600).read())
    print('  ', to, os.path.getsize(to) // 1024, 'KB')
a = argparse.ArgumentParser(); s = a.add_subparsers(dest='c', required=True)
q = s.add_parser('search'); q.add_argument('words'); q.add_argument('--type', default='models', choices=['models', 'hdris', 'textures'])
g = s.add_parser('get'); g.add_argument('id'); g.add_argument('--res', default='2k'); g.add_argument('--to', default='assets')
a = a.parse_args()
if a.c == 'search':
    w = a.words.lower().split(); r = []
    for k, d in j('assets?t=' + a.type).items():
        t = ' '.join([k, d['name'], *d.get('tags', []), *d.get('categories', [])]).lower(); n = sum(x in t for x in w)
        if n: r.append((n, d.get('download_count', 0), k, d))
    for n, _, k, d in sorted(r, key=lambda x: x[:2], reverse=True)[:20]:
        z = d.get('dimensions'); size = ' x '.join(f'{v/1000:.2f}' for v in z) + ' m' if z else ''
        print(f"{k:34} {size:24} {', '.join(d.get('tags', [])[:6])}")
else:
    f = j('files/' + a.id); d = os.path.join(a.to, a.id)
    if 'hdri' in f: x = f['hdri'].get(a.res) or list(f['hdri'].values())[0]; save(x['hdr']['url'], os.path.join(d, a.id + '.hdr'))
    elif 'gltf' in f and 'Diffuse' not in f or 'gltf' in f and j('info/' + a.id).get('type') == 2:
        x = f['gltf'].get(a.res) or list(f['gltf'].values())[0]; x = x['gltf']; save(x['url'], os.path.join(d, x['url'].split('/')[-1]))
        for p, y in x['include'].items(): save(y['url'], os.path.join(d, p))
    elif 'Diffuse' not in f: raise SystemExit('Nothing downloaded: Poly Haven has no glTF version of ' + a.id + '. Take another model.')
    else:
        for m in ('Diffuse', 'nor_gl', 'Rough', 'Displacement'):
            if m in f: x = f[m].get(a.res) or list(f[m].values())[0]; y = x.get('jpg') or x.get('png') or list(x.values())[0]; save(y['url'], os.path.join(d, m + '.' + y['url'].split('.')[-1]))
    print('Licence: CC0, https://polyhaven.com/a/' + a.id)
