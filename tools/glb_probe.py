# -*- coding: utf-8 -*-
"""看 GLB 里到底有什么：动画名、时长、骨骼名、层级。
不依赖任何第三方库，直接解 GLB 容器 + JSON chunk。
"""
import json, struct, sys, os

def load_glb(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'glTF', 'not a glb'
    ver, total = struct.unpack('<II', b[4:12])
    off = 12
    js, bins = None, None
    while off < total:
        ln, typ = struct.unpack('<II', b[off:off + 8])
        data = b[off + 8: off + 8 + ln]
        if typ == 0x4E4F534A:
            js = json.loads(data.decode('utf-8'))
        elif typ == 0x004E4942:
            bins = data
        off += 8 + ln + ((4 - ln % 4) % 4 if ln % 4 else 0)
    return js, bins

def main(path):
    j, B = load_glb(path)
    print('==', os.path.basename(path), 'bytes(bin)=%d' % (len(B) if B else 0))
    print('nodes:', len(j.get('nodes', [])), ' meshes:', len(j.get('meshes', [])),
          ' skins:', len(j.get('skins', [])), ' anims:', len(j.get('animations', [])))
    print('\n-- animations --')
    for i, a in enumerate(j.get('animations', [])):
        mx = 0.0
        for s in a['samplers']:
            acc = j['accessors'][s['input']]
            mx = max(mx, acc.get('max', [0])[0])
        print('  [%d] %-20s channels=%-4d dur=%.3fs' % (i, a.get('name', '?'), len(a['channels']), mx))
    print('\n-- node tree --')
    ch_of = {c['target']['node'] for a in j.get('animations', []) for c in a['channels']}
    kids = set()
    for n in j['nodes']:
        kids.update(n.get('children', []))
    roots = [i for i in range(len(j['nodes'])) if i not in kids]

    def walk(i, d):
        n = j['nodes'][i]
        tag = '*' if i in ch_of else ' '
        print('  %s%s %-2d %-28s t=%s' % ('  ' * d, tag, i,
              n.get('name', '?')[:28],
              [round(v, 3) for v in n.get('translation', [0, 0, 0])]))
        for c in n.get('children', []):
            walk(c, d + 1)
    for r in roots:
        walk(r, 0)
    print('\n(* = 有动画通道)')

if __name__ == '__main__':
    for p in sys.argv[1:]:
        main(p)
        print()
