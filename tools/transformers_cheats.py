#!/usr/bin/env python3
"""Install the TU1-adapted XYZEngine trainer toggles in the generated game code.

The source trainer only handles TU0.  Its three modification sites are instruction hooks at
0x8213196c, 0x820dc440 and 0x82102624.  In the TU1 image of this port the same instructions are
at 0x82131984, 0x820dc458 and 0x8210263c (each +0x18 bytes); see docs/transformers-cheats-zh.md.
This script applies the equivalent C++ logic to the corresponding generated functions.  It is
run at the end of tools/post_codegen.py and restores its own edits before that pipeline starts.

Usage: python tools/transformers_cheats.py [--gen DIR] [--restore]
"""
import argparse
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN_DEFAULT = os.path.join(ROOT, 'app', 'generated')
INCLUDE = '#include "transformers_cheats.h"'


def mark(name, body):
    return (f'\t// transformers-nx cheat begin: {name}\n' + body +
            f'\t// transformers-nx cheat end: {name}\n')


PATCHES = [
    (
        'renut_recomp.31.cpp', 'sub_82131690', 'damage',
        '\t// lfs f1,112(r1)\n'
        '\tfb1.u32 = REX_LOAD_D_U32(r1l.u32, 112);\n'
        '\tctx.f1.f64 = rex::ppc::SingleToDoublePure(fb1.u32);\n'
        '\t// addi r3,r31,1728\n'
        '\tctx.r3.s64 = ctx.r31.s64 + 1728;\n'
        '\t// stfs f1,1168(r31)\n',
        '\t// lfs f1,112(r1)\n'
        '\tfb1.u32 = REX_LOAD_D_U32(r1l.u32, 112);\n'
        '\tctx.f1.f64 = rex::ppc::SingleToDoublePure(fb1.u32);\n'
        '\t// addi r3,r31,1728\n'
        '\tctx.r3.s64 = ctx.r31.s64 + 1728;\n'
        + mark('damage',
               '\t// TU1 0x82131984: original TU0 hook 0x8213196C (Demi God / Instant Kill).\n'
               '\t// Apply before both the stored value (fb1) and the argument (f1) are used.\n'
               '\tfb1.u32 = transformers::cheats::AdjustDamageBits(fb1.u32, ctx.r10.u32);\n'
               '\tctx.f1.f64 = rex::ppc::SingleToDoublePure(fb1.u32);\n') +
        '\t// stfs f1,1168(r31)\n',
    ),
    (
        'renut_recomp.15.cpp', 'sub_820DC3E0', 'ammo',
        'loc_820DC470:\n'
        '\t// rlwimi r9,r11,14,9,17\n',
        'loc_820DC470:\n'
        + mark('ammo',
               '\t// TU1 0x820DC458: original TU0 hook 0x820DC440.  r4 is the requested ammo\n'
               '\t// subtraction, r11 the remaining ammo; overwrite the subtraction result for\n'
               '\t// a one-round shot only (the adapted form of the trainer\'s role guard).\n'
               '\tctx.r11.u64 = transformers::cheats::AdjustAmmoAfterShot(ctx.r11.u32, ctx.r4.u32);\n') +
        '\t// rlwimi r9,r11,14,9,17\n',
    ),
    (
        'renut_recomp.19.cpp', 'sub_821024F8', 'nitro',
        '\t// fadds f0,f13,f0\n'
        '\tctx.f0.f64 = REX_FADDS(ctx.f13.f64, ctx.f0.f64);\n',
        '\t// fadds f0,f13,f0\n'
        '\tctx.f0.f64 = REX_FADDS(ctx.f13.f64, ctx.f0.f64);\n'
        + mark('nitro',
               '\t// TU1 0x8210263C: original TU0 patch 0x82102624.  The trainer replaces the\n'
               '\t// fadds addend f0 with the inherited f17 register; keep the same instruction.\n'
               '\tif (transformers::cheats::Active(transformers::cheats::kInfiniteNitro)) {\n'
               '\t\tctx.f0.f64 = REX_FADDS(ctx.f13.f64, ctx.f17.f64);\n'
               '\t}\n'),
    ),
]


def restore_text(text):
    text = text.replace('\t' + INCLUDE + '\n', '', 1) if ('\t' + INCLUDE + '\n') in text else text
    if INCLUDE + '\n' in text:
        text = text.replace(INCLUDE + '\n', '', 1)
    for _, _, name, _, _ in PATCHES:
        text = re.sub(r'\t// transformers-nx cheat begin: ' + re.escape(name) +
                      r'\n.*?\t// transformers-nx cheat end: ' + re.escape(name) + r'\n',
                      '', text, flags=re.S)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gen', default=GEN_DEFAULT)
    ap.add_argument('--restore', action='store_true')
    args = ap.parse_args()
    changed = 0
    for filename, function, name, old, new in PATCHES:
        path = os.path.join(args.gen, filename)
        with open(path, encoding='utf-8', newline='') as f:
            original = f.read()
        text = restore_text(original)
        if not args.restore:
            start = text.find('DEFINE_REX_FUNC(' + function + ')')
            if start < 0:
                raise SystemExit(f'{filename}: generated function {function} is missing')
            end = text.find('\nDEFINE_REX_FUNC(', start + 1)
            end = len(text) if end < 0 else end
            block = text[start:end]
            if block.count(old) != 1:
                raise SystemExit(f'{filename}: {function}: hook anchor occurs {block.count(old)} times '
                                 f'(expected 1); regenerate with the matching TU1 basefile or update '
                                 f'tools/transformers_cheats.py')
            block = block.replace(old, new, 1)
            text = text[:start] + block + text[end:]
            first, rest = text.split('\n', 1)
            text = first + '\n' + INCLUDE + '\n' + rest
        if text != original:
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(text)
            changed += 1
            print(f'transformers_cheats: {filename} {function}: {name} ' +
                  ('restored' if args.restore else 'installed'))
    print(f'transformers_cheats: {changed} generated file(s) written' +
          (' (restore)' if args.restore else ''))


if __name__ == '__main__':
    main()
