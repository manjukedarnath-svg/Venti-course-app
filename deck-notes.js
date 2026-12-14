/* Slides / Notes switch for every talk.
   Slides: the talk as it is. Notes: the slide shrinks and the speaker notes for the
   current slide sit beside it (below it on a phone), with the next slide's title and
   previous/next buttons. Press N to switch. Open a talk with ?view=notes to start in Notes.
   Presenter opens the deck's own presenter window (the same as pressing P).
   Notes come from each slide's data-speaker-notes. This replaces the older N strip. */
(function () {
  if (window.__vcDeckNotes) return; window.__vcDeckNotes = true;
  if (/[?&]_snthumb=/.test(location.search) || window.self !== window.top && /thumb/i.test(window.name || '')) return;
  const INK = '#1B1A17', PAPER = '#F3EDE3', EMBER = '#B04428', MUTED = '#6E6A63', LINE = '#D2C5B1';
  const MONO = "500 12px/1 'IBM Plex Mono', ui-monospace, monospace";
  let mode = /[?&]view=notes\b/.test(location.search) ? 'notes' : 'slides';
  try { if (!/[?&]view=/.test(location.search) && sessionStorage.getItem('vc-deck-view') === 'notes') mode = 'notes'; } catch (e) {}
  let deck = null, idx = 0, idleT = null;

  const css = document.createElement('style');
  css.textContent = '@media print { #vc-view-switch, #vc-notes-pane { display:none !important; } deck-stage { right:0 !important; bottom:0 !important; } }';
  document.head.appendChild(css);

  const sw = document.createElement('div');
  sw.id = 'vc-view-switch';
  sw.setAttribute('role', 'group'); sw.setAttribute('aria-label', 'View');
  sw.style.cssText = 'position:fixed; top:12px; right:12px; z-index:2147483600; display:flex; gap:0; background:' + PAPER + '; border:1px solid ' + LINE + '; border-radius:999px; padding:3px; box-shadow:0 2px 10px rgba(0,0,0,.25); transition:opacity .3s;';
  const mk = (v, label) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.v = v; b.textContent = label;
    b.style.cssText = 'min-height:44px; min-width:76px; padding:0 16px; border:0; border-radius:999px; cursor:pointer; font:' + MONO + '; letter-spacing:.14em; text-transform:uppercase;';
    b.addEventListener('click', ev => { ev.stopPropagation(); setMode(v); }); return b; };
  const bS = mk('slides', 'Slides'), bN = mk('notes', 'Notes');
  const bP = document.createElement('button'); bP.type = 'button'; bP.textContent = 'Presenter';
  bP.title = 'Opens a window with the notes, the next slide and a clock (same as P)';
  bP.style.cssText = 'min-height:44px; padding:0 16px; border:0; border-radius:999px; cursor:pointer; background:transparent; color:' + INK + '; font:' + MONO + '; letter-spacing:.14em; text-transform:uppercase;';
  bP.addEventListener('click', ev => { ev.stopPropagation(); window.dispatchEvent(new KeyboardEvent('keydown', { key: 'p', bubbles: true })); });
  sw.append(bS, bN, bP);

  const pane = document.createElement('aside');
  pane.id = 'vc-notes-pane';
  const PANE = 'position:fixed; z-index:2147483500; background:' + PAPER + '; color:' + INK + '; box-sizing:border-box; display:flex; flex-direction:column; gap:14px; overflow:auto; font-family:"Hanken Grotesk", system-ui, sans-serif;';
  pane.style.cssText = 'position:fixed; z-index:2147483500; background:' + PAPER + '; color:' + INK + '; box-sizing:border-box; display:none; flex-direction:column; gap:14px; overflow:auto; font-family:"Hanken Grotesk", system-ui, sans-serif;';
  pane.addEventListener('keydown', e => e.stopPropagation());
  const head = document.createElement('div'); head.style.cssText = 'font:' + MONO + '; letter-spacing:.14em; text-transform:uppercase; color:' + MUTED + '; padding-right:180px; line-height:1.5;';
  const title = document.createElement('div'); title.style.cssText = "font:400 30px/1.1 'Instrument Serif', Georgia, serif; letter-spacing:-.01em;";
  const body = document.createElement('div'); body.style.cssText = 'font-size:19px; line-height:1.6; white-space:pre-wrap;';
  const next = document.createElement('div'); next.style.cssText = 'font:' + MONO + '; letter-spacing:.12em; text-transform:uppercase; color:' + EMBER + '; line-height:1.5; margin-top:auto; padding-top:10px; border-top:1px solid ' + LINE + ';';
  const nav = document.createElement('div'); nav.style.cssText = 'display:flex; gap:10px;';
  const nb = (t, d) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t;
    b.style.cssText = 'flex:1; min-height:44px; border:1px solid ' + LINE + '; border-radius:6px; background:#fff; color:' + INK + '; font:' + MONO + '; letter-spacing:.14em; text-transform:uppercase; cursor:pointer;';
    b.addEventListener('click', () => go(d)); return b; };
  nav.append(nb('← Previous', -1), nb('Next →', 1));
  pane.append(head, title, body, next, nav);

  const visible = () => deck ? Array.from(deck.children).filter(n => n.tagName === 'SECTION') : [];
  function go(d) {
    if (!deck) return;
    const all = visible(); let i = idx;
    do { i += d; } while (i >= 0 && i < all.length && all[i].hasAttribute('data-deck-skip'));
    if (i >= 0 && i < all.length && typeof deck.goTo === 'function') deck.goTo(i);
  }
  const plain = h => { const t = document.createElement('div'); t.innerHTML = h || ''; return (t.textContent || '').replace(/\s+/g, ' ').trim(); };
  function fill() {
    const all = visible(); if (!all.length) return;
    const shown = all.filter(s => !s.hasAttribute('data-deck-skip'));
    const s = all[idx] || all[0];
    const pos = shown.indexOf(s);
    const h = s.querySelector('h1, h2');
    head.textContent = (pos >= 0 ? 'Slide ' + (pos + 1) + ' of ' + shown.length : 'Backup slide') + ' · speaker notes';
    title.innerHTML = '';
    title.textContent = h ? plain(h.innerHTML) : (s.getAttribute('data-label') || '');
    body.textContent = s.getAttribute('data-speaker-notes') || 'No notes for this slide.';
    let n = idx + 1; while (n < all.length && all[n].hasAttribute('data-deck-skip')) n++;
    next.textContent = n < all.length ? 'Next · ' + (all[n].getAttribute('data-label') || '') : 'Last slide';
    pane.scrollTop = 0;
  }
  function layout() {
    if (!deck) return;
    const wide = window.innerWidth >= 900;
    if (mode === 'notes') {
      const w = Math.round(Math.min(560, Math.max(340, window.innerWidth * 0.34)));
      const h = Math.round(window.innerHeight * 0.46);
      deck.style.right = wide ? w + 'px' : '0';
      deck.style.bottom = wide ? '0' : h + 'px';
      pane.style.cssText = PANE + (wide
        ? '; top:0; right:0; bottom:0; left:auto; width:' + w + 'px; height:auto; padding:72px 28px 24px; border-left:1px solid ' + LINE + ';'
        : '; left:0; right:0; bottom:0; top:auto; width:auto; height:' + h + 'px; padding:20px 16px 16px; border-top:1px solid ' + LINE + ';');
      fill();
    } else {
      deck.style.right = ''; deck.style.bottom = '';
      pane.style.display = 'none';
    }
    bP.style.display = wide ? '' : 'none';
    [bS, bN].forEach(b => { const on = b.dataset.v === mode; b.style.background = on ? INK : 'transparent'; b.style.color = on ? PAPER : INK; b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    window.dispatchEvent(new Event('resize'));
  }
  function setMode(m) { mode = m; try { sessionStorage.setItem('vc-deck-view', m); } catch (e) {} layout(); wake(); }
  function wake() {
    sw.style.opacity = '1'; sw.style.pointerEvents = 'auto';
    clearTimeout(idleT);
    if (mode === 'slides' && !matchMedia('(hover: none)').matches) idleT = setTimeout(() => { sw.style.opacity = '0'; sw.style.pointerEvents = 'none'; }, 3000);
  }
  function init() {
    deck = document.querySelector('deck-stage');
    if (!deck) { setTimeout(init, 300); return; }
    document.body.append(pane, sw);
    if (typeof deck.index === 'number') idx = deck.index;
    document.addEventListener('slidechange', e => { if (e.detail && typeof e.detail.index === 'number') { idx = e.detail.index; if (mode === 'notes') fill(); } });
    window.addEventListener('keydown', e => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const t = e.target; if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      if (e.key === 'n' || e.key === 'N') { setMode(mode === 'notes' ? 'slides' : 'notes'); e.preventDefault(); e.stopImmediatePropagation(); }
    }, true);
    ['mousemove', 'touchstart', 'keydown'].forEach(ev => window.addEventListener(ev, wake, { passive: true }));
    window.addEventListener('resize', () => { if (mode === 'notes' && !layout.busy) { layout.busy = true; requestAnimationFrame(() => { layout.busy = false; const wide = window.innerWidth >= 900; if (wide !== layout.wide) { layout.wide = wide; layout(); } }); } });
    window.addEventListener('beforeprint', () => { if (deck) { deck.style.right = ''; deck.style.bottom = ''; } });
    window.addEventListener('afterprint', layout);
    layout.wide = window.innerWidth >= 900;
    layout(); wake();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
