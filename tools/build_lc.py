#!/usr/bin/env python3
"""Build the ARDS long case (PICU Master Class 2026) in the ARDS–asthma formats.

    python3 tools/build_lc.py            # talks/ards-long-case.html, live, room ALC (phones set support and give orders)
    WORDS=1 python3 tools/build_lc.py    # talks/ards-long-case-words.html, live, room ALCW (phones type the order)
    python3 tools/build_lc_discuss.py    # talks/ards-long-case-discussion.html, no phones

One girl from the ER to home: 17 stages (tools/lcdata.py). The builder is tools/build_aa.py's build_case; this file only
writes its own phone entries (keys lc*, wlc*, sc-lc_*, xalc*) and its own waveforms (vent-graphics.js, LC-START/END).
"""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_aa as aa
import build_decks as bd
from lcdata import LC, STAGES

APP = bd.APP
WORDS = aa.WORDS
aa.SCB['sc-lc'] = {'id': 'sc-lc', 'stages': STAGES}
aa.ILL['sc-lc'] = [s['illus'] for s in STAGES]
C = dict(LC, kind='ards', pfx='lc', vent_from=3, theory=[s.get('theory') or [] for s in STAGES])


def write_vg():
    p = os.path.join(APP, 'vent-graphics.js'); t = open(p).read()
    vg = {k.replace('aa-', 'lc-', 1): v for k, v in aa.VG.items()}
    block = '    // LC-START (ARDS long case live deck: one screen each, from tools/build_lc.py)\n' + ''.join(f"    '{k}': {json.dumps(v)},\n" for k, v in vg.items()) + '    // LC-END\n'
    if '// LC-START' in t:
        old = t[t.index('    // LC-START'):t.index('    // LC-END') + len('    // LC-END\n')]
        keep = {m.group(1) for m in re.finditer(r"'(lc-w?lc[^']*)'", old)} - set(vg)   # the other version's screens
        keepblk = ''.join(l + '\n' for l in old.splitlines() if re.match(r"\s+'(lc-[^']*)'", l) and re.match(r"\s+'(lc-[^']*)'", l).group(1) in keep)
        block = block.replace('    // LC-END\n', keepblk + '    // LC-END\n')
        t = t.replace(old, block)
    else:
        t = t.replace('    // AA-START', block + '    // AA-START', 1)
    open(p, 'w').write(t)


def build():
    code = 'ALCW' if WORDS else 'ALC'
    out = bd.title_slide('PICU Master Class 2026 · ARDS long case', 'One girl, three <em>days</em>',
                         ('You set the support and type your orders on your phone, in your own words. ' if WORDS else 'You set the support and give the orders on your phone. ') + 'Your patient answers you; the room\'s patients answer us.',
                         'One two-year-old with influenza B and S. aureus, from the ER to home: NIV, the airway, protective ventilation, PEEP, VILI and P-SILI, prone, the right ventricle at 2 am, HFOV, iNO, VA ECMO, the parents, the cytokine storm and weaning. Every phone follows its own patient; at fixed points the story moves on for everyone. We judge by how sick the patients got, not by who picked the right box.')
    out += bd.join_slide(code, f'Scan the code to join; no account needed. Or open the app, tap Live session and type {code}. Late joiners: the code is on every slide.')
    out += aa.build_case(C, 1, code)
    out += bd.reuse('disease-specific.html', 'ARDS in one list')
    out += bd.close_slide('Judge by the <em>patient</em>', 'The same girl in the app: Cases · the simulator and the case discussions.',
                          'The patient tells you how you did. Thank you.', 'ARDS long case')
    out += bd.appendix('disease-specific.html', 'PARDS definition', 'Part 4')
    return bd.shell('ARDS long case · live' + (' · typed orders' if WORDS else ''), out, code)


if __name__ == '__main__':
    bd.USED.clear(); bd._POCUS_DONE.clear()
    t = build()
    t = t.replace('Case 1 of 2', 'The long case').replace('Case 1 · the room', 'The room').replace('Case 1 · take-aways', 'Take-aways').replace('Case 1 · ', '')
    t = t.replace('scenario="aa-', 'scenario="lc-').replace('"wave": "aa-', '"wave": "lc-')
    SUB = '<span style="font-size:.6em; vertical-align:-.12em;">2</span>'
    def _sub(m):
        return re.sub(r'>([^<]*)<', lambda x: '>' + x.group(1).replace('₂', SUB) + '<', m.group(0))
    t = re.sub(r'<(h1|h2)\b[^>]*>.*?</\1>', _sub, t, flags=re.S)
    t = re.sub(r'<(span|div)\b[^>]*font-family:var\(--font-display\)[^>]*>[^<]*(?:<em>[^<]*</em>[^<]*)*</\1>', _sub, t)
    write_vg()
    OUT = 'ards-long-case-words.html' if WORDS else 'ards-long-case.html'
    open(os.path.join(APP, 'talks', OUT), 'w').write(t)
    secs = re.findall(r'<section [^>]*>', t)
    print(OUT, len([x for x in secs if 'data-deck-skip' not in x]), 'visible of', len(secs))
    p = os.path.join(APP, 'index.html'); s = open(p).read()
    a, b = s.index('// LIVE-START'), s.index('// LIVE-END')
    live = json.loads(re.search(r'const LIVE = (\{.*\});', s[a:b], re.S).group(1))
    KEYS = r'wlc\d|wsc-lc_|xalcw\d' if WORDS else r'lc\d|sc-lc_|xalc\d'
    new = json.loads(json.dumps({k: v for k, v in bd.LIVE_OUT.items() if re.match(KEYS, k)}, ensure_ascii=False).replace('"aa-', '"lc-').replace('Case 1 of 2', 'The long case').replace('Case 1 · ', ''))
    live.update(new)
    s = s[:a] + '// LIVE-START (generated from the CP interactions talk builder and tools/build_decks.py)\nconst LIVE = ' + json.dumps(live, ensure_ascii=False) + ';\n' + s[b:]
    open(p, 'w').write(s)
    print('LIVE entries', len(new))
