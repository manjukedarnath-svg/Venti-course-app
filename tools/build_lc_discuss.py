#!/usr/bin/env python3
"""ARDS long case, discussion version, no phones: talks/ards-long-case-discussion.html.

    python3 tools/build_lc.py && python3 tools/build_lc_discuss.py

Same format as talks/difficult-scenarios.html (its page shell is reused): per stage the chart, one question,
the answer and the take-away. Stage text from tools/lcdata.py; waveforms are the lc-lc* screens build_lc.py wrote.
"""
import os, re, json, html
from lcdata import LC, STAGES

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = lambda x: html.escape(str(x), quote=True)
MONO = 'font-family:var(--font-mono); letter-spacing:.14em; text-transform:uppercase;'
LOGO = ('<div data-logo-plate="1" style="position:absolute; right:28px; bottom:16px; display:flex; align-items:center; gap:22px; background:#FFFFFF; border-radius:4px; padding:8px 16px; z-index:5; pointer-events:none;">'
        '<img src="../assets/logo-kims.png" alt="KIMS Hospitals Bengaluru" style="height:44px; width:auto; display:block;"><span style="width:1px; height:36px; background:#D2C5B1;"></span>'
        '<img src="../assets/logo-cuddles.png" alt="KIMS Cuddles Mother &amp; Child Centre" style="height:36px; width:auto; display:block;"></div>')
NOTES = []
VG = open(os.path.join(APP, 'vent-graphics.js')).read()


def sec(label, body, notes, pad='80px 120px', extra='display:flex; flex-direction:column; gap:36px;', chord=''):
    NOTES.append(notes)
    return (f'<section data-label="{e(label)}" data-screen-label="{len(NOTES):02d}"{" data-chord=" + chr(34) + chord + chr(34) if chord else ""} data-speaker-notes="{e(notes)}" '
            f'style="background:var(--surface-page); color:var(--text-primary); padding:{pad}; box-sizing:border-box; {extra}">\n{body}\n{LOGO}\n</section>\n\n')


def em_last(t):
    return re.sub(r'(\S+)$', r'<em>\1</em>', e(t))


def head(title, tag):
    return (f'<div style="flex:none; display:flex; justify-content:space-between; align-items:baseline; gap:40px;"><h2 style="margin:0; flex:1; min-width:0; font-family:var(--font-display); font-weight:400; font-size:84px; line-height:1; letter-spacing:-.01em; text-wrap:balance;">{title}</h2>'
            f'<span style="{MONO} font-size:24px; color:var(--text-secondary); text-align:right; flex:none;">{e(tag)}</span></div>')


def lab(t, fs=20):
    return f'<span style="{MONO} font-size:{fs}px; color:var(--text-secondary);">{e(t)}</span>'


def gas(abg):
    return '<div style="display:flex; flex-wrap:wrap; gap:8px 36px;">' + ''.join(f'<span style="font-family:var(--font-mono); font-size:27px;">{e(k)} {e(v)}</span>' for k, v in abg) + '</div>'


def vit_grid(vit):
    return '<div style="display:grid; grid-template-columns:repeat(2,1fr); gap:8px 32px;">' + ''.join(
        f'<div style="display:flex; justify-content:space-between; gap:16px; border-bottom:1px solid var(--border-subtle); padding:5px 0;">{lab(k)}'
        f'<span style="font-family:var(--font-mono); font-size:24px; text-align:right;">{e(v)}</span></div>' for k, v in vit) + '</div>'


def table(tb):
    th = ''.join(f'<th style="{MONO} font-size:16px; color:var(--text-secondary); padding:8px; text-align:center; border-bottom:1px solid var(--border-default);">{e(h)}</th>' for h in tb['head'])
    rows = ''.join('<tr>' + ''.join(f'<td style="font:500 22px/1.2 var(--font-mono); padding:7px; text-align:center; border-bottom:1px solid var(--border-subtle);">{e(c)}</td>' for c in r) + '</tr>' for r in tb['rows'])
    return (f'<div style="flex:1; min-height:0; background:#FFFFFF; border:1px solid var(--border-subtle); border-radius:6px; padding:12px 14px;"><table style="width:100%; border-collapse:collapse;"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>'
            f'<span style="display:block; margin-top:8px; font-size:17px; line-height:1.35; color:var(--text-secondary);">{e(tb.get("note", ""))}</span></div>')


def order(st, i):
    """The options in a fixed shuffled order, so the right one is not always A."""
    k = (i * 3 + 1) % 4
    return [st['opts'][(j + k) % 4] for j in range(4)]


def opt_cards(opts, reveal=False):
    out = ''
    for L, o in zip('ABCD', opts):
        ok = reveal and o[1]
        out += (f'<div style="display:flex; gap:24px; align-items:center; padding:20px 26px; border-radius:4px; border:{"2px solid var(--success); background:var(--success-soft)" if ok else "1px solid var(--border-default); background:transparent"};">'
                f'<span style="font-family:var(--font-mono); font-size:26px; color:var(--text-secondary);">{L}</span><span style="font-size:{28 if len(o[0]) > 60 else 32}px; line-height:1.3;">{e(o[0])}</span></div>')
    return out


def build():
    n = len(STAGES)
    out = sec('Title', (f'<span style="{MONO} font-size:26px; color:var(--text-secondary);">PICU Master Class 2026 · Case discussion · ARDS long case · 90 min</span>'
                        '<div style="display:flex; flex-direction:column; gap:36px;"><h1 style="margin:0; font-family:var(--font-display); font-weight:400; font-size:150px; line-height:.94; letter-spacing:-.02em;">One girl, three <em>days</em></h1>'
                        f'<p style="margin:0; font-weight:300; font-size:48px; line-height:1.3; color:var(--text-secondary);">Influenza, S. aureus, ARDS, the right heart and ECMO: {n} decisions.</p></div>'
                        f'<div style="display:flex; flex-direction:column; gap:12px;"><span style="{MONO} font-size:24px; color:var(--text-primary);">Dr Manju Kedarnath</span>'
                        f'<span style="{MONO} font-size:24px; color:var(--text-secondary);">Senior consultant and clinical lead · Pediatrics, Peds ER and PICU</span>'
                        f'<span style="{MONO} font-size:24px; color:var(--text-secondary);">KIMS Hospitals, Electronic City, Bangalore</span></div>'),
              'One two-year-old with influenza B and S. aureus, from your ER to home on day 20. At every step I show you the bedside and the screen, and you commit to an answer before I move on.',
              pad='120px 140px', extra='display:flex; flex-direction:column; justify-content:space-between;', chord='dusk')
    pts = ['One child, one decision at a time', 'Read the bedside and the screen', 'Choose A, B, C or D', 'Then the take-away']
    out += sec('How this works', head('Commit, then <em>argue</em>', 'Format') + '<div style="flex:1; display:flex; flex-direction:column; justify-content:center; gap:44px; max-width:1560px;">' + ''.join(
        f'<div style="display:flex; gap:24px; align-items:baseline;"><span style="flex:none; width:14px; height:14px; border-radius:50%; background:var(--text-accent); transform:translateY(-6px);"></span><span style="font-size:50px; line-height:1.25; text-wrap:balance;">{p}</span></div>' for p in pts) + '</div>',
        'Each stage has the chart, the monitor and one question. Pick an answer out loud. The wrong answers are as instructive as the right one, so I will tell you why each one fails.')
    for i, st in enumerate(STAGES):
        tag = f'Stage {i + 1} of {n}'
        title = em_last(st['t'])
        left = f'<div style="display:flex; flex-direction:column; gap:14px; min-width:0;">{lab(LC["name"] + " · " + st["t"])}<p style="margin:0; font-size:28px; line-height:1.4; text-wrap:pretty;">{e(st["story"])}</p>'
        if st.get('vit'): left += lab('Vitals') + vit_grid(st['vit'])
        if st.get('exam'): left += lab('At the bedside') + ''.join(f'<span style="font-size:25px; line-height:1.35;">{e(x)}</span>' for x in st['exam'])
        if st.get('vent'): left += lab('Ventilator') + f'<span style="font-family:var(--font-mono); font-size:25px; line-height:1.5;">{e(st["vent"])}</span>'
        if st.get('abg'): left += lab('Blood gas · arterial') + gas(st['abg'])
        left += '</div>'
        right = (f'<div style="display:flex; flex-direction:column; gap:14px; min-width:0; min-height:0;"><div data-illus="1" style="flex:0 0 40%; min-height:0; border-radius:6px; overflow:hidden; background:#F4EFE6; border:1px solid var(--border-subtle);">'
                 f'<img src="../assets/illus/{st["illus"]}.jpg" alt="The patient at the bedside" style="display:block; width:100%; height:100%; object-fit:cover;"></div>')
        wave = f'lc-lc{i}'
        if st.get('table'):
            right += table(st['table'])
        elif st.get('img'):
            right += f'<div style="flex:1; min-height:0; border-radius:4px; background:#0E1012 url(../{st["img"]}) center/contain no-repeat;"></div>' + lab('Chest X-ray · AP')
        elif st.get('vent') and f"'{wave}'" in VG:
            right += (f'<div style="flex:1; min-height:280px; position:relative;"><x-import component-from-global-scope="vent-trace" scenario="{wave}" lanes="pf" theme="paper" font="20" lw="3" marks="off" style="position:absolute; inset:0;" hint-size="100%,100%"></x-import></div>'
                      + lab('Monitor · pressure and flow'))
        right += '</div>'
        facts = ' '.join([st['story']] + ([f'Vitals: ' + ', '.join(f'{k} {v}' for k, v in st['vit']) + '.'] if st.get('vit') else []) + ([f'Gas: ' + ', '.join(f'{k} {v}' for k, v in st['abg']) + '.'] if st.get('abg') else []) + ([f'Ventilator: {st["vent"]}.'] if st.get('vent') else []))
        out += sec(st['t'] + ' · chart', head(title, tag) + f'<div style="flex:1; min-height:0; display:grid; grid-template-columns:7fr 5fr; gap:72px; align-items:stretch;">{left}{right}</div>', facts + ' Read it, then the question.')
        opts = order(st, i)
        qside = f'<div style="display:flex; flex-direction:column; gap:28px; min-width:0;"><p style="margin:0; font-family:var(--font-display); font-size:60px; line-height:1.1; text-wrap:balance;">{e(st["q"])}</p>' + (gas(st['abg']) if st.get('abg') else '') + '</div>'
        wrong = ' '.join(f'{L}: {o[2]}' for L, o in zip('ABCD', opts) if not o[1])
        out += sec(st['t'] + ' · question', head(title, 'Commit to an answer') + f'<div style="flex:1; min-height:0; display:grid; grid-template-columns:1fr 1fr; gap:72px; align-items:stretch;">{qside}<div style="display:flex; flex-direction:column; gap:20px; min-width:0; align-self:start;">{opt_cards(opts)}</div></div>',
                   st['q'] + ' Commit before I move on. ' + wrong)
        rL, r = next((L, o) for L, o in zip('ABCD', opts) if o[1])
        out += sec(st['t'] + ' · answer', head(title, 'Answer') + f'<div style="flex:1; min-height:0; display:grid; grid-template-columns:1fr 1fr; gap:72px; align-items:stretch;">{qside}<div style="display:flex; flex-direction:column; gap:20px; min-width:0; align-self:start;">{opt_cards(opts, True)}'
                   f'<p style="margin:0; font-size:28px; line-height:1.45; text-wrap:pretty;"><strong style="color:var(--success); font-weight:600;">{rL}.</strong> {e(r[2])}</p></div></div>', r[2])
        bullets = [x.strip() for x in re.split(r'(?<=[.;:])\s+', st['teach']) if x.strip()]
        out += sec(st['t'] + ' · take away', head('Take <em>away</em>', tag) + '<div style="flex:1; display:flex; flex-direction:column; justify-content:center; gap:44px; max-width:1560px;">' + ''.join(
            f'<div style="display:flex; gap:24px; align-items:baseline;"><span style="flex:none; width:14px; height:14px; border-radius:50%; background:var(--text-accent); transform:translateY(-6px);"></span><span style="font-size:{50 if len(b) < 60 else 42}px; line-height:1.25; text-wrap:balance;">{e(b[0].upper() + b[1:].rstrip(".;:"))}</span></div>' for b in bullets) + '</div>',
            st['teach'])
    deb = STAGES[-1]['debrief']
    out += sec('Debrief', head('<em>Debrief</em>', LC['name']) + '<div style="flex:1; display:grid; grid-template-columns:1fr 1fr; gap:18px 72px; align-content:center;">' + ''.join(
        f'<div style="display:flex; gap:24px; padding:16px 0; border-top:1px solid var(--border-subtle);"><span style="font-family:var(--font-display); font-size:44px; line-height:1; color:var(--text-accent); width:48px; flex:none;">{k + 1}</span><span style="font-size:30px; line-height:1.35; text-wrap:pretty;">{e(x)}.</span></div>' for k, x in enumerate(deb)) + '</div>',
        '. '.join(deb) + '.')
    out += sec('Close', (f'<span style="{MONO} font-size:30px; color:var(--text-secondary);">Tonight</span>'
                         '<h2 style="margin:0; font-family:var(--font-display); font-weight:400; font-size:120px; line-height:.95; letter-spacing:-.02em;">Replay her in the <em>app</em></h2>'
                         '<p style="margin:0; font-size:44px; line-height:1.3; color:var(--text-secondary);">VentCourse · Live session · the ARDS long case decks</p>'),
               'The same girl runs live in the app: the branching deck (room ALC) and the typed-orders deck (room ALCW). Thank you.', pad='120px 140px', extra='display:flex; flex-direction:column; justify-content:flex-end; gap:32px;', chord='dusk')
    return out


if __name__ == '__main__':
    tpl = open(os.path.join(APP, 'talks', 'difficult-scenarios.html')).read()
    a = tpl.index('<section '); b = tpl.rindex('</section>') + len('</section>')
    body = build()
    hd = tpl[:a]
    i = hd.index('<script type="application/json" id="speaker-notes">') + len('<script type="application/json" id="speaker-notes">')
    j = hd.index('</script>', i)
    hd = hd[:i] + json.dumps(NOTES, ensure_ascii=False).replace('</', '<\\/') + hd[j:]
    hd = re.sub(r'(<title>)[^<]*(</title>)', r'\1ARDS long case · discussion\2', hd)
    SUB = '<span style="font-size:.6em; vertical-align:-.12em;">2</span>'
    body = re.sub(r'<(h1|h2)\b[^>]*>.*?</\1>', lambda m: re.sub(r'>([^<]*)<', lambda x: '>' + x.group(1).replace('₂', SUB) + '<', m.group(0)), body, flags=re.S)
    out = hd + body + tpl[b:]
    open(os.path.join(APP, 'talks', 'ards-long-case-discussion.html'), 'w').write(out)
    print('ards-long-case-discussion.html', len(NOTES), 'slides')
