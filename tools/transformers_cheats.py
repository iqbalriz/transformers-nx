#!/usr/bin/env python3
"""Install the TU1-adapted XYZEngine trainer toggles in the generated game code.

The source trainer only handles TU0.  Its three modification sites are instruction hooks at
0x8213196c, 0x820dc440 and 0x82102624.  In the TU1 image of this port the corresponding
instructions are at 0x82131984, 0x820dc458 and 0x8210263c (each +0x18 bytes); see
docs/transformers-cheats-zh.md.  This script applies the equivalent C++ logic to the
corresponding generated functions.  It is run at the end of tools/post_codegen.py and restores
its own edits before that pipeline starts.

The split of generated functions between renut_recomp.N.cpp files is not stable between
machines or codegen runs, so functions are located by their DEFINE_REX_FUNC name across all
generated translation units, never by a hard-coded filename.

Usage: python tools/transformers_cheats.py [--gen DIR] [--restore]
"""
import argparse
import glob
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
        'sub_82131690', 'damage',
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
               '\t// TU1 0x82131984: TU0 hook 0x8213196C (Demi God / Instant Kill).\n'
               '\t// r10 is caller-saved and the guest calls above have overwritten it.  Read the\n'
               '\t// same flag the trainer used from the live target: [r31+1580] bit 17.\n'
               '\t// Apply before both the stored value (fb1) and the argument (f1) are used.\n'
               '\t// Pass it directly: this function has gotos, so a local with a dynamic initializer\n'
               '\t// here would be jumped over and is ill-formed C++.\n'
               '\tfb1.u32 = transformers::cheats::AdjustDamageBits(\n'
               '\t    fb1.u32, (REX_LOAD_D_U32(ctx.r31.u32, 1580) >> 17) & 1u);\n'
               '\tctx.f1.f64 = rex::ppc::SingleToDoublePure(fb1.u32);\n') +
        '\t// stfs f1,1168(r31)\n',
    ),
    (
        'sub_820DC3E0', 'ammo',
        'loc_820DC470:\n'
        '\t// rlwimi r9,r11,14,9,17\n',
        'loc_820DC470:\n'
        + mark('ammo',
               '\t// TU1 0x820DC458: TU0 hook 0x820DC440.  r4 is the requested ammo\n'
               '\t// subtraction and r11 the remaining ammo.  The trainer changed the result\n'
               '\t// only on its positive-result path and for a one-round shot; r11 == 0 on\n'
               '\t// the other path.  Its inherited-r22 callback sentinel is TU0 register\n'
               '\t// allocation specific and is never set by this TU1 function.\n'
               '\tctx.r11.u64 = transformers::cheats::AdjustAmmoAfterShot(ctx.r11.u32, ctx.r4.u32);\n') +
        '\t// rlwimi r9,r11,14,9,17\n',
    ),
    (
        'sub_821024F8', 'nitro',
        '\t// fadds f0,f13,f0\n'
        '\tctx.f0.f64 = REX_FADDS(ctx.f13.f64, ctx.f0.f64);\n',
        '\t// fadds f0,f13,f0\n'
        '\tctx.f0.f64 = REX_FADDS(ctx.f13.f64, ctx.f0.f64);\n'
        + mark('nitro',
               '\t// TU1 0x8210263C: TU0 hook 0x82102624.  [r31+212] is boost time used:\n'
               '\t// the normal addend at 0x8275403C is the frame time written each frame;\n'
               '\t// once the sum reaches 5.0 (0x82024D64) the boost ends and the bar empties.\n'
               '\t// The TU0 trainer reused f17 as the addend, but TU1 does not initialize\n'
               '\t// f17 here.  Keep the used time at zero so the bar stays full instead.\n'
               '\tif (transformers::cheats::Active(transformers::cheats::kInfiniteNitro)) {\n'
               '\t\tctx.f0.f64 = 0.0; // [r31+212] = boost time used; keep it at 0 so the bar stays full\n'
               '\t}\n'),
    ),
]


def restore_text(text):
    for prefix in ('\t', ''):
        include = prefix + INCLUDE + '\n'
        if include in text:
            text = text.replace(include, '', 1)
            break
    for _, name, _, _ in PATCHES:
        text = re.sub(r'\t// transformers-nx cheat begin: ' + re.escape(name) +
                      r'\n.*?\t// transformers-nx cheat end: ' + re.escape(name) + r'\n',
                      '', text, flags=re.S)
    return text


def generated_files(gen):
    # recompiled game units are split into renut_recomp.N.cpp; do not rely on which split
    # file holds a function (the split differs between codegen machines).
    return sorted(path for path in glob.glob(os.path.join(gen, 'renut_recomp*.cpp')) if os.path.isfile(path))


def function_block(text, function):
    needle = 'DEFINE_REX_FUNC(' + function + ')'
    start = text.find(needle)
    if start < 0:
        return None
    if text.find(needle, start + 1) >= 0:
        raise SystemExit(f'{function}: DEFINE_REX_FUNC occurs more than once in one generated file')
    # A definition starts at the beginning of a line.  The following definition or EOF ends it.
    following = re.search(r'(?m)^DEFINE_REX_FUNC\(', text[start + len(needle):])
    end = len(text) if following is None else start + len(needle) + following.start()
    return start, end


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gen', default=GEN_DEFAULT)
    ap.add_argument('--restore', action='store_true')
    args = ap.parse_args()
    files = generated_files(args.gen)
    if not files:
        raise SystemExit(f'{args.gen}: no generated renut_recomp*.cpp files found')
    found = {}
    changed = 0
    for path in files:
        with open(path, encoding='utf-8', newline='') as f:
            original = f.read()
        text = restore_text(original)
        installed = []
        if not args.restore:
            for function, name, old, new in PATCHES:
                block_range = function_block(text, function)
                if block_range is None:
                    continue
                if function in found:
                    raise SystemExit(f'{function}: generated more than once ({found[function]} and {path})')
                start, end = block_range
                block = text[start:end]
                if block.count(old) != 1:
                    raise SystemExit(f'{path}: {function}: hook anchor occurs {block.count(old)} times '
                                     f'(expected 1); regenerate with the matching TU1 basefile or update '
                                     f'tools/transformers_cheats.py')
                text = text[:start] + block.replace(old, new, 1) + text[end:]
                found[function] = os.path.basename(path)
                installed.append(name)
            if installed:
                first, rest = text.split('\n', 1)
                text = first + '\n' + INCLUDE + '\n' + rest
        if text != original:
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(text)
            changed += 1
            base = os.path.basename(path)
            for function, name, _, _ in PATCHES:
                if name in installed:
                    print(f'transformers_cheats: {base} {function}: {name} installed')
                elif args.restore and re.search(r'transformers-nx cheat begin: ' + re.escape(name) + r'\b', original):
                    print(f'transformers_cheats: {base} {function}: {name} restored')
    if not args.restore:
        missing = [function for function, _, _, _ in PATCHES if function not in found]
        if missing:
            raise SystemExit('transformers_cheats: generated functions missing: ' + ', '.join(missing))
        for function, name, _, _ in PATCHES:
            print(f'transformers_cheats: {name}: {found[function]} ({function})')
    print(f'transformers_cheats: {changed} generated file(s) written' +
          (' (restore)' if args.restore else ''))


if __name__ == '__main__':
    main()
