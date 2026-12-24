"""Unmounted Punch reader. A client's open items, and one record per action.

Work side only: never call this from a Caesar route.

Rules (Dec 24 design review):
- A company and a deal are separate records. A portfolio company can also have
  an open deal or request, so one client can have several open items and can
  appear in both Pipeline and Portfolio.
- One record per action. Home, Act, Pipeline, Portfolio, the item's page and
  the company page all show the same record, by id. Completing it once
  completes it everywhere, because there is nothing else to complete.
- Nothing here writes. complete() returns the one change for the caller to
  save after Taylor taps.
"""
import re

KINDS = ('deal', 'request', 'quarterly_call', 'investor_check_in')
MOVES = ('you', 'them', 'stalled', 'done')  # deal_stage.whose_move, without 'passed'
PASSED = 'passed'                           # a deal he passed on: left out everywhere
VIEWS = ('home', 'act', 'pipeline', 'portfolio', 'item', 'company')
_ORDER = {m: n for n, m in enumerate(MOVES)}


def _plain(text):
    return re.sub(r'[^a-z0-9]+', ' ', str(text).lower()).strip()


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def _load(read_items, read_actions):
    items = {}
    passed = set()
    for i in read_items():
        _work(i)
        if i['kind'] not in KINDS or i['move'] not in MOVES + (PASSED,):
            raise ValueError('unknown item kind or move')
        if i['id'] in items or i['id'] in passed:
            raise ValueError('duplicate item id')
        if i['move'] == PASSED:
            if i['kind'] != 'deal':
                raise ValueError('only a deal can be passed on')
            passed.add(i['id'])
            continue
        items[i['id']] = i
    actions, seen, twins, first = [], set(), [], {}
    for a in read_actions():
        _work(a)
        if a['id'] in seen:
            raise ValueError('duplicate action id')  # one record per action
        seen.add(a['id'])
        if a['item_id'] in passed:
            continue  # nothing is left to do on a deal he passed on
        item = items.get(a['item_id'])
        if item is None:
            raise ValueError('action has no item')
        if a['company_id'] != item['company_id']:
            raise ValueError('action and item name different companies')
        if a.get('done_at'):
            continue
        same = (a['item_id'], _plain(a['title']))
        if same in first:
            twins.append((a['item_id'], [first[same], a['id']]))  # written twice: show the first, report both
            continue
        first[same] = a['id']
        actions.append(a)
    actions.sort(key=lambda a: (a.get('due') or '9999-12-31', str(a['id'])))
    return items, actions, twins


def client_items(*, authorize, read_items, read_actions, company_id):
    """read_items() -> [{'id', 'company_id', 'kind', 'title', 'move', 'stage': deals only}]
    read_actions() -> [{'id', 'item_id', 'company_id', 'title', 'due': 'YYYY-MM-DD' or None, 'done_at': time or None}]

    Returns {'company_id', 'items': [{'id', 'kind', 'title', 'stage', 'move', 'actions': [open action ids]}],
             'needs_you': int, 'in_pipeline': bool, 'possible_duplicates': [[kept id, hidden id]]}
    Items: your move first, then waiting on them, then stalled. A deal he passed on is left out with its
    actions. An item that is done and has no open action is left out.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    items, actions, twins = _load(read_items, read_actions)
    rows = []
    for i in items.values():
        if i['company_id'] != company_id:
            continue
        mine = [a['id'] for a in actions if a['item_id'] == i['id']]
        if i['move'] == 'done' and not mine:
            continue
        rows.append(dict(id=i['id'], kind=i['kind'], title=i['title'], stage=i.get('stage'), move=i['move'], actions=mine))
    rows.sort(key=lambda r: (_ORDER[r['move']], KINDS.index(r['kind']), str(r['id'])))
    shown = {r['id'] for r in rows}
    return dict(company_id=company_id, items=rows, needs_you=sum(r['move'] == 'you' for r in rows),
                in_pipeline=any(r['kind'] == 'deal' and r['move'] != 'done' for r in rows),
                possible_duplicates=[pair for item_id, pair in twins if item_id in shown])


def open_actions(*, authorize, read_items, read_actions, view, key=None, today=None):
    """The open action records a screen shows, soonest due first. Every screen gets
    the same records, never copies.
    view: 'act' (all); 'home' (due today or overdue; needs today='YYYY-MM-DD');
          'pipeline' (on deals); 'portfolio' (on everything else);
          'item' (key = item id); 'company' (key = company id).
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    if view not in VIEWS:
        raise ValueError('unknown view')
    if view in ('item', 'company') and key is None:
        raise ValueError('key required')
    if view == 'home' and not (isinstance(today, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', today)):
        raise ValueError('today required')
    items, actions, _ = _load(read_items, read_actions)
    keep = dict(
        act=lambda a: True,
        home=lambda a: bool(a.get('due')) and a['due'][:10] <= today,
        pipeline=lambda a: items[a['item_id']]['kind'] == 'deal',
        portfolio=lambda a: items[a['item_id']]['kind'] != 'deal',
        item=lambda a: a['item_id'] == key,
        company=lambda a: a['company_id'] == key,
    )[view]
    return [a for a in actions if keep(a)]


def needs_you(*, authorize, read_items):
    """How many open items are waiting on Taylor, for "3 deals and clients need you".
    A client with two items waiting counts twice: each is its own thing to move."""
    if authorize() is not True:
        raise PermissionError('owner required')
    rows = list(read_items())
    _work(*rows)
    if any(i['move'] not in MOVES + (PASSED,) for i in rows):
        raise ValueError('unknown move')
    return sum(i['move'] == 'you' for i in rows)


def complete(actions, action_id, *, at):
    """Returns {'id', 'done_at'} for the caller to save, or None when it is already done.
    Only for Taylor's own tap. Completing twice changes nothing."""
    if not isinstance(at, str) or not at:
        raise ValueError('time required')
    _work(*actions)
    found = [a for a in actions if a['id'] == action_id]
    if len(found) != 1:
        raise ValueError('unknown action' if not found else 'duplicate action id')
    return None if found[0].get('done_at') else dict(id=action_id, done_at=at)
