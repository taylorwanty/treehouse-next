"""Reads every word design/prototype.html shows and writes the list into design/COPY.md.

Not a module and not a test: a one-off reading tool, kept so the list can be made again.
It opens the prototype file in a headless browser with the network shut off, taps every
button it can find, screen by screen, and writes down the words that appear. It changes
nothing in the prototype. Needs Playwright with Chromium, so `python3 -m unittest` never
runs it; the tests read the COPY.md it wrote.

Run from the repository root:  python3 design/copy_crawl.py
"""
import heapq
import html
import json
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
PROTOTYPE = HERE / 'prototype.html'
COPY = HERE / 'COPY.md'
START, END = '<!-- read from the prototype: start -->', '<!-- read from the prototype: end -->'

# Typed where the prototype asks for words, so that the screens behind a filled-in box are reached.
# These are the crawler's words, not the prototype's, and are left out of the list.
SAMPLE = 'Sample words'
SAID = (SAMPLE, 'Remind me to call Theo and ask Punch about Harbor Robotics', 'Plan a trip to Seattle',
        'I had eggs for lunch', 'Add Pinecrest Robotics')
SEARCHED = ('a', 'harbor', 'theo', 'zzzz')

INIT = r"""
(() => {
  const Real = Date;
  class Fixed extends Real { constructor(...a) { if (a.length) super(...a); else super(2026, 11, 24, 9, 0, 0); } }
  Fixed.now = () => new Fixed().getTime();
  window.Date = Fixed;
  const timers = []; let n = 0;
  window.setTimeout = (f, ms) => { timers.push({ id: ++n, f, ms: ms || 0 }); return n; };
  window.clearTimeout = id => { const i = timers.findIndex(t => t.id === id); if (i >= 0) timers.splice(i, 1); };
  window.setInterval = () => ++n; window.clearInterval = () => {};
  window.__next = () => { if (!timers.length) return false; timers.sort((a, b) => a.ms - b.ms || a.id - b.id);
    const t = timers.shift(); try { t.f(); } catch (e) {} return true; };
  window.__drop = () => { timers.length = 0; };
  window.claude = { hot: { snapshot: f => { window.__snap = f; }, ready: b => { window.__boot = b; b(); } } };

  const $ = q => document.querySelector(q);
  const shown = el => !!(el && el.getClientRects().length) && getComputedStyle(el).visibility !== 'hidden';
  const inline = el => { const d = getComputedStyle(el).display; return d.startsWith('inline') || d === 'contents'; };
  const tidy = t => (t || '').replace(/\s+/g, ' ').trim();
  const kind = el => {
    const b = el.closest('button,a,[data-a]');
    if (b) return b.matches('a[href]') ? 'link out' : el.closest('.dim,.red,.warn') ? 'button, second line' : 'button';
    if (el.closest('h1')) return 'title';
    if (el.closest('h2,h3')) return 'heading';
    if (el.closest('.lab')) return 'label';
    if (el.closest('.tag')) return 'tag';
    if (el.closest('.warn,.red')) return 'warning line';
    if (el.closest('.dim,.st,.hint')) return 'dim helper line';
    if (el.closest('.msg')) return 'chat message';
    return 'text';
  };
  const REGIONS = [['strip', '#strip'], ['top', '#top'], ['off', '#off'], ['main', '#main'], ['composer', '#composer'],
                   ['nav', '#nav'], ['sheet', '#sheet'], ['toast', '#toast']];
  const walk = (el, r, out) => {
    if (el.nodeType !== 1 || !shown(el) || el.closest('svg')) {
      if (el.nodeType === 1 && el.matches && el.matches('svg[aria-label]') && shown(el)) out.push({ r, k: 'spoken label', t: tidy(el.getAttribute('aria-label')) });
      return;
    }
    const label = el.getAttribute('aria-label'); if (label) out.push({ r, k: 'spoken label', t: tidy(label) });
    if (el.matches('input,textarea')) {
      if (el.placeholder) out.push({ r, k: 'placeholder', t: tidy(el.placeholder) });
      if (el.value && el.type !== 'number' && el.type !== 'checkbox' && el.type !== 'radio') out.push({ r, k: 'filled in already', t: tidy(el.value) });
      return;
    }
    if (el.matches('select')) { [...el.options].forEach(o => out.push({ r, k: 'choice', t: tidy(o.textContent) })); return; }
    const kids = [...el.children].filter(c => !c.closest('svg') && c.tagName !== 'svg');
    const deep = [...el.querySelectorAll('*')].filter(c => !c.closest('svg') && shown(c));
    if (!deep.some(c => !inline(c) || c.matches('input,textarea,select,button'))) {
      const t = tidy(el.innerText); if (t) out.push({ r, k: kind(el), t });
      deep.forEach(c => { const a = c.getAttribute('aria-label'); if (a) out.push({ r, k: 'spoken label', t: tidy(a) }); });
      return;
    }
    el.childNodes.forEach(c => {
      if (c.nodeType === 3) { const t = tidy(c.textContent); if (t) out.push({ r, k: kind(el), t }); }
      else if (c.nodeType === 1) walk(c, r, out);
    });
  };
  const collect = () => {
    const units = [];
    for (const [r, q] of REGIONS) { const el = $(q); if (el && shown(el)) walk(el, r, units); }
    const open = shown($('#sheet'));
    return { S: JSON.stringify(window.__snap()), sheet: open, sheetTitle: open ? tidy(($('#sheet h2') || {}).innerText) : '',
             h1: tidy(($('#main h1') || {}).innerText), units };
  };
  const targets = () => {
    const open = shown($('#sheet'));
    const list = [...document.querySelectorAll(open ? '#sheet [data-a]' : '#app [data-a]')].filter(e => shown(e) && !e.matches('a[href]'));
    const out = list.map((e, i) => ({ i }));
    document.querySelectorAll(open ? '#sheet form' : '#app form').forEach((f, j) => { if (shown(f)) out.push({ form: j }); });
    if (open && $('#sheet #q')) out.push({ q: 1 });
    return out;
  };
  const fill = text => document.querySelectorAll((shown($('#sheet')) ? '#sheet' : '#app') + ' input, ' + (shown($('#sheet')) ? '#sheet' : '#app') + ' textarea')
    .forEach(f => { if (!shown(f) || f.readOnly || f.value || f.type === 'checkbox' || f.type === 'radio') return;
      f.value = f.type === 'number' ? '1' : text; f.dispatchEvent(new Event('input', { bubbles: true })); });
  const act = st => {
    const open = shown($('#sheet')), root = open ? '#sheet' : '#app';
    if (st.fill) fill(st.fill);
    if (st.q) { const q = $('#sheet #q'); if (!q) return false; q.value = st.q; q.dispatchEvent(new Event('input', { bubbles: true })); return true; }
    if (st.form !== undefined) { const f = [...document.querySelectorAll(root + ' form')][st.form]; if (!f) return false; f.requestSubmit(); return true; }
    const el = [...document.querySelectorAll(root + ' [data-a]')].filter(e => shown(e) && !e.matches('a[href]'))[st.i];
    if (!el) return false; el.click(); return true;
  };
  const restore = state => {
    window.__drop(); document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }));
    try { localStorage.clear(); } catch (e) {}
    document.querySelectorAll('#app input, #app textarea').forEach(f => { f.value = ''; });
    window.__boot(state ? JSON.parse(state) : undefined); $('#toast').hidden = true;
  };
  // Returns what is on screen after each moment: straight after the tap, then after each waiting step.
  window.__run = (state, path) => {
    restore(state);
    let ok = true, frames = [];
    path.forEach((st, n) => { if (!ok) return; if (n === path.length - 1) window.__drop(); ok = act(st); });
    if (!ok) return null;
    frames.push(collect());
    let guard = 0; while (window.__next() && guard++ < 12) frames.push(collect());
    return { frames, targets: targets() };
  };
})();
"""


def crawl(seconds=420, depth=7):
    from playwright.sync_api import sync_playwright
    seen, order, toasts = set(), [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={'width': 412, 'height': 900}, offline=True)
        context.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        context.add_init_script(INIT)
        page = context.new_page()
        page.on('dialog', lambda d: d.dismiss())
        page.goto(PROTOTYPE.as_uri())

        def note(frame, came_from):
            """Files each unit under its screen; returns whether anything new was seen."""
            state = json.loads(frame['S'])
            base = screen_of(state, frame)
            new = 0
            for u in frame['units']:
                if any(s in u['t'] for s in SAID) or u['t'] in SEARCHED:
                    continue
                said = [x for x in re.split(r'(?<=[.!?]) ', u['t']) if x]
                if u['k'] == 'filled in already' and len(set(said)) < len(said):
                    continue  # the same sentence added twice by tapping one choice again: the crawler's doing
                if u['r'] == 'toast':
                    key = ('toast', u['k'], re.sub(r'\d+', '#', u['t']))
                    if key not in seen:
                        seen.add(key)
                        toasts.append((u['t'], u['k'], came_from))
                        new += 1
                    continue
                where = {'strip': 'Always there', 'top': 'Always there', 'nav': 'Always there', 'off': 'Always there',
                         'composer': 'Chat', 'sheet': 'Sheet: ' + (frame['sheetTitle'] or '(no title)')}.get(u['r'], base)
                # A line that differs from an earlier one on the same screen only in its numbers is the same wording.
                key = (where, u['k'], re.sub(r'\d+', '#', u['t']))
                if key not in seen:
                    seen.add(key)
                    order.append((where, u['k'], u['t'], when_of(state)))
                    new += 1
            return new

        first = page.evaluate('([s,p]) => window.__run(s,p)', [None, []])
        note(first['frames'][-1], 'start')
        queue = [(0, 0, first['frames'][-1]['S'], [], first['targets'], 0)]
        count = 0
        done_nodes, views = set(), set()
        stop = time.time() + seconds
        while queue and time.time() < stop:
            _, _, state, path, targets, deep = heapq.heappop(queue)  # the screen that showed the most new words first
            for t in targets:
                steps = []
                if 'i' in t:
                    steps = [dict(t)] + ([dict(t, fill=SAMPLE)] if path else [])
                elif 'form' in t:
                    steps = [dict(t)] + [dict(t, fill=s) for s in SAID]
                elif 'q' in t:
                    steps = [dict(q=s) for s in SEARCHED]
                for st in steps:
                    out = page.evaluate('([s,p]) => window.__run(s,p)', [state, path + [st]])
                    if not out:
                        continue
                    came = screen_of(json.loads(state), None)
                    new = 0
                    for f in out['frames']:
                        new += note(f, came)
                    last = out['frames'][-1]
                    s2 = json.loads(last['S'])
                    view = (s2.get('tab'), s2.get('page'), s2.get('scope'), s2.get('time'), s2.get('seg'),
                            s2.get('filter'), s2.get('proj'), s2.get('offline'), last['sheetTitle'] if last['sheet'] else None)
                    fresh = view not in views
                    views.add(view)
                    if not (new or fresh) or deep >= depth:
                        continue
                    if last['sheet']:
                        node = (state, json.dumps(path + [st]))
                        if node not in done_nodes and len(path) < 8:
                            done_nodes.add(node)
                            count += 1
                            heapq.heappush(queue, (-new, count, state, path + [st], out['targets'], deep + 1))
                    else:
                        node = (last['S'], '[]')
                        if node not in done_nodes:
                            done_nodes.add(node)
                            count += 1
                            heapq.heappush(queue, (-new, count, last['S'], [], out['targets'], deep + 1))
        left = len(queue)
        browser.close()
    return order, toasts, left


TABS = {'home': 'Home', 'intel': 'Intelligence', 'news': 'News', 'act': 'Act', 'chat': 'Chat'}
PAGES = {'meet': 'Meeting page', 'deal': 'Deal page', 'port': 'Portfolio company page', 'co': 'Funded company page',
         'firm': 'Investor page', 'person': 'Person page', 'mate': 'Colleague page', 'trip': 'Trip page',
         'kin': 'Family or friend page', 'deals': 'Pipeline and portfolio', 'venture': 'Intelligence page: Venture',
         'deep': 'Intelligence page: Deep Tech Radar', 'investor': 'Intelligence page: Investors', 'pros': 'Prospects',
         'vault': 'Records check', 'events': 'Intelligence page: Events and networking', 'world': 'Intelligence page: World',
         'invest': 'Intelligence page: Investment', 'cal': 'Calendar and trips', 'family': 'Family and friends',
         'mix': 'Investment check', 'money': 'Money', 'health': 'Health'}
TIMES = {'am': 'morning', 'mid': 'midday', 'pm': 'evening'}


def screen_of(state, frame):
    if state.get('page') and state.get('tab') == 'intel':  # a page is drawn only under Intelligence
        k = str(state['page']).split(':')[0]
        return PAGES.get(k, 'Page: ' + k)
    if state.get('tab') == 'chat' and state.get('proj') is not None:
        return 'Project chat'
    return TABS.get(state.get('tab'), str(state.get('tab')))


def when_of(state):
    bits = [{'all': 'All', 'work': 'Work', 'personal': 'Personal'}.get(state.get('scope'), str(state.get('scope')))]
    if state.get('page') and state.get('tab') == 'intel':
        bits.append(str(state['page']))
    elif state.get('tab') == 'home':
        bits.append(TIMES.get(state.get('time'), str(state.get('time'))))
    elif state.get('tab') == 'act':
        bits.append(str(state.get('seg')))
    elif state.get('tab') == 'news':
        bits.append(str(state.get('filter')))
    elif state.get('tab') == 'chat':
        bits.append(str(state.get('agent')))
    if state.get('offline'):
        bits.append('offline')
    return ', '.join(bits)


def not_reached(order, toasts):
    """Plain wording in the prototype's own file that no screen showed while the crawler was looking."""
    def flat(t):
        return re.sub(r'\d+', '#', html.unescape(t).replace('`', "'")).strip()
    script = PROTOTYPE.read_text()
    script = script[script.index('<script'):]
    found = set(re.findall(r">([^<>`${}'\"=;&\[]*[A-Za-z]{3}[^<>`${}'\"=;&\[]*)<", script))
    found |= set(re.findall(r"toast\('([^'$]+)'", script))
    seen = ' \n '.join(flat(o[2]) for o in order) + ' \n ' + ' \n '.join(flat(t[0]) for t in toasts)
    return sorted(html.unescape(f).strip() for f in found if flat(f) and flat(f) not in seen)


def cell(text):
    return text.replace('\\', '\\\\').replace('|', '\\|').replace('`', "'")


def render(order, toasts):
    names = []
    for where, _, _, _ in order:
        if where not in names:
            names.append(where)
    front = ['Always there'] + list(TABS.values()) + ['Project chat']
    names = ([n for n in front if n in names] + [n for n in names if n not in front and not n.startswith('Sheet: ')]
             + sorted(n for n in names if n.startswith('Sheet: ')))
    lines = [START, '']
    for name in names:
        lines += ['### ' + name, '', '| Kind | Words | First seen with |', '|---|---|---|']
        lines += ['| %s | %s | %s |' % (k, cell(t), cell(w)) for where, k, t, w in order if where == name]
        lines.append('')
    lines += ['### Toasts', '', '| Kind | Words | First seen from |', '|---|---|---|']
    lines += ['| %s | %s | %s |' % ('toast' if k != 'button' else 'toast button', cell(t), cell(w)) for t, k, w in toasts]
    lines += ['', '### In the prototype file but not reached', '', '| Kind | Words | First seen with |', '|---|---|---|']
    lines += ['| not reached | %s | the file only |' % cell(t) for t in not_reached(order, toasts)]
    lines += ['', END]
    return '\n'.join(lines)


if __name__ == '__main__':
    order, toasts, left = crawl(*(int(a) for a in sys.argv[1:3]))
    block = render(order, toasts)
    old = COPY.read_text() if COPY.exists() else START + '\n' + END + '\n'
    a, b = old.index(START), old.index(END) + len(END)
    COPY.write_text(old[:a] + block + old[b:])
    sys.stdout.write('%d lines of words, %d toasts, %d screens still waiting when it stopped\n' % (len(order), len(toasts), left))
