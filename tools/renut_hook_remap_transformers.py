#!/usr/bin/env python3
"""transformers-nx (2026-12-09, from kanelynch-nx's renut_hook_remap_kanelynch.py): moves Renut's hook table
(app/src/renut_engine/gpu/d3d/hooks/*.cpp, at Beautiful Katamari's addresses, XDK 2.0.5632) to Transformers: The Game's
functions (XDK 2.0.5426, hexic2-nx's Direct3D build). One-off per hook state of the tree; docs/transformers-notes.md,
"Renut at Transformers' Direct3D", has the method and the evidence.

Each hook line names its D3D function in its first comment (`BANJO_RENUT_HOOK(sub_X, F_hook);  // <D3D name>  // ...`).
Sources for that name, in this order:
  1. tools/renut_hook_map_transformers.txt: `<D3D name> <address or -> <evidence>` written by hand (they win;
     `-` = not linked here, leave unhooked);
  2. out/renut_map/placed.json: hexic2-nx's hook list (same XDK) moved by the constant-shift runs of its objects,
     each kept only with Katamari's instruction count (state hooks also found in this game's state tables).
A hooked line none of them maps becomes BANJO_RENUT_UNHOOKED_* (compiled, registered nowhere: a Katamari address is
another function here). Lines Katamari left unhooked stay unhooked; the report lists any that have a placement here, for a
look by hand. Two hooks may not map to one address: the second is left unhooked and reported. Lines with no D3D name
(the tiling raw hooks) are left for hand edits and reported.

  python -P tools/renut_hook_remap_transformers.py [--dry-run]
"""
import argparse
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu', 'd3d', 'hooks')
MAP = os.path.join(ROOT, 'out', 'renut_map')
LINE = re.compile(r'^(\s*)BANJO_RENUT_(UNHOOKED_)?(HOOK|HOOK_SHARED|HOOK_RAW|HOOK_RAW_SHARED)\((sub_[0-9A-Za-z_]+)([,)])(.*)$')
NAME = re.compile(r'^[^/]*;\s*//\s*([A-Za-z0-9_]+)\b')
TAG = '// transformers-nx:'


def load():
    hand = {}
    for line in open(os.path.join(ROOT, 'tools', 'renut_hook_map_transformers.txt'), encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        name, addr, why = line.split(None, 2)
        hand[name] = (None if addr == '-' else f'sub_{addr.upper()}', 'by hand: ' + why.strip())
    placed = {k: (f'sub_{v.upper()}', "Hexic 2's hook moved by its object's shift, Katamari's instruction count")
              for k, v in json.load(open(os.path.join(MAP, 'placed.json'))).items()}
    return hand, placed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    hand, states = load()
    used = {}
    report = []
    counts = {'hand': 0, 'state': 0, 'unhooked': 0, 'kept unhooked': 0, 'no name': 0}
    for fname in sorted(os.listdir(HOOKS)):
        if not fname.endswith('.cpp'):
            continue
        path = os.path.join(HOOKS, fname)
        text = open(path, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.split(nl)
        changed = False
        for k, line in enumerate(lines):
            m = LINE.match(line)
            if not m or TAG in line:
                continue
            indent, unhooked, kind, old, sep, rest = m.groups()
            n = NAME.match(line)
            name = n.group(1) if n else None
            target, why, src = None, None, None
            if not name or name.startswith('katamari'):
                counts['no name'] += 1
                report.append(f'{fname:12s} {old} no D3D name: by hand')
                continue
            if name in hand:
                (target, why), src = hand[name], 'hand'
            elif name in states:
                (target, why), src = states[name], 'state'
            else:
                why = 'not placed'
            if unhooked:
                counts['kept unhooked'] += 1
                report.append(f'{fname:12s} {name:48s} unhooked in Katamari; here: {target or "-"} ({why})')
                continue
            if target and target in used:
                why = f'{target} already taken by {used[target]}'
                target = None
            if target:
                used[target] = name
                counts[src] += 1
                new = f'{indent}BANJO_RENUT_{kind}({target}{sep}{rest}  {TAG} Katamari {old}, {why}'
            else:
                counts['unhooked'] += 1
                new = f'{indent}BANJO_RENUT_UNHOOKED_{kind}({old}{sep}{rest}  {TAG} not hooked ({why})'
            report.append(f'{fname:12s} {name:48s} {old} -> {target or "-":12s} {why}')
            if new != line:
                lines[k] = new
                changed = True
        if changed and not a.dry_run:
            open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    out = os.path.join(MAP, 'remap_report.txt')
    open(out, 'w').write('\n'.join(report) + '\n')
    print(counts, 'report:', out)


if __name__ == '__main__':
    main()
