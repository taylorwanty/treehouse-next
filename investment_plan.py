"""Unmounted Caesar reader. Taylor's investment plan: questions first, then his choice.

Personal side only: never call this from a Punch route.

Rules (Dec 24 design review and build plan):
- Caesar asks six questions about what the money is for. They can be answered
  before any account is connected.
- Later Caesar offers two or three mixes, each saying what it gives up. Taylor
  chooses. Until he has chosen, there is no plan.
- No comparison of what he owns against a target is shown until his own plan
  exists. Holdings are not even read before then.
- Research opinions (a newsletter's list, a view on a kind of holding) are kept
  apart from his decisions (his answers, his chosen mix). An opinion can be
  reviewed later or asked about. It never becomes a trade here.
- Company stock is left out. Nothing here buys, sells or moves money.
"""
import re

QUESTIONS = (
    dict(key='purpose', text='What is this money for, first?',
         choices=('Retirement', 'A home', 'Freedom to stop working', 'Not sure yet')),
    dict(key='horizon', text='When might you need a good part of it?',
         choices=('Within 3 years', '3 to 10 years', 'More than 10 years')),
    dict(key='drop', text='If it fell 25% in a year, what would you do?', choices=('Sell some', 'Do nothing', 'Buy more')),
    dict(key='cash_months', text='How many months of cash do you want set aside?', choices=('3', '6', '12')),
    dict(key='never', text='What do you never want to own, or never sell?', choices=('Nothing comes to mind',)),
    dict(key='cadence', text='How often do you want ideas?', choices=('Weekly', 'Monthly', 'Only big changes')),
)
KEYS = tuple(q['key'] for q in QUESTIONS)
STAGES = ('questions', 'goals_saved', 'choose_mix', 'plan')
OPINION_KINDS = ('added_to_list', 'left_list', 'view')
OPINION_ACTIONS = ('review_later', 'ask_caesar')  # never buy or sell
LEFT_OUT = 'company_stock'
NEAR = 5  # points away from plan before a row is marked
NO_COMPARISON = 'No comparison is shown until you have your own plan.'
STOCK_NOTE = 'Your company stock is left out.'
LEFT_LIST_NOTE = 'Leaving a list isn’t a reason to sell by itself.'
NEXT_NOTE = 'Next, once accounts are connected, Caesar shows two or three mixes and what each gives up. You choose.'
_DAY = re.compile(r'\d{4}-\d{2}-\d{2}')


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _personal(*records):
    """A record marked for the work side is refused, so nothing crosses. No mark means personal."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'personal') != 'personal':
            raise ValueError('personal records only')


def _answers(read_answers):
    raw = dict(read_answers() or {})
    if set(raw) - set(KEYS):
        raise ValueError('unknown question')
    return {k: v.strip() for k, v in raw.items() if isinstance(v, str) and v.strip()}


MAX_ANSWER = 2000  # an answer longer than this is refused, not cut


def _need(record, *fields):
    """A record that is not a dictionary, lacks a field that is read, or has an id that is not text
    or a whole number, is refused: nothing is guessed from half a record."""
    if not isinstance(record, dict) or any(f not in record for f in fields):
        raise ValueError('a record is missing a field')
    if 'id' in fields and (isinstance(record['id'], bool) or not isinstance(record['id'], (str, int))):
        raise ValueError('an id must be text or a whole number')
    return record


def _rows(value, name):
    if not isinstance(value, (list, tuple)):
        raise ValueError(name + ' must be a list')
    return value


def _mixes(read_mixes):
    mixes = list(_rows(read_mixes() or [], 'mixes'))
    _personal(*mixes)
    if not mixes:
        return []
    if len(mixes) not in (2, 3):
        raise ValueError('two or three mixes')
    if len({_need(m, 'id', 'name', 'shares')['id'] for m in mixes}) != len(mixes):
        raise ValueError('duplicate mix id')
    for m in mixes:
        shares = m['shares']
        if not isinstance(shares, dict) or not all(isinstance(k, str) and k.strip() for k in shares):
            raise ValueError('mix shares must be named kinds of holding')
        if LEFT_OUT in shares:
            raise ValueError('company stock is left out of every mix')
        if any(type(v) is not int or v < 0 for v in shares.values()) or sum(shares.values()) != 100:
            raise ValueError('mix shares must be whole numbers that add to 100')
        if not str(m.get('gives_up') or '').strip():
            raise ValueError('each mix must say what it gives up')
    return mixes


def _held(read_holdings):
    """Share of everything except company stock, in whole points per kind of holding."""
    totals = {}
    for h in _rows(read_holdings() or [], 'holdings'):
        _personal(_need(h, 'percent', 'asset_class'))
        share = h['percent']
        if isinstance(share, bool) or not isinstance(share, (int, float)) or not 0 <= share < float('inf'):
            raise ValueError('percent must be a number, 0 or more')
        if not isinstance(h['asset_class'], str) or not h['asset_class'].strip():
            raise ValueError('a holding needs its kind')
        if h['asset_class'] != LEFT_OUT:
            totals[h['asset_class']] = totals.get(h['asset_class'], 0) + h['percent']
    whole = sum(totals.values())
    return {k: round(v * 100 / whole) for k, v in totals.items()} if whole else None


def _compare(held, shares):
    rows = []
    for name in list(shares) + sorted(k for k in held if k not in shares):
        have, plan = held.get(name, 0), shares.get(name, 0)
        gap = have - plan
        rows.append(dict(asset_class=name, have=have, plan=plan, gap=gap,
                         flag='over' if gap >= NEAR else 'under' if gap <= -NEAR else 'near'))
    return rows


def _opinions(read_opinions, comparison):
    out, dropped = [], 0
    by_class = {r['asset_class']: r for r in comparison or []}
    for o in _rows(read_opinions() or [], 'opinions'):
        _personal(_need(o, 'id', 'kind', 'text'))
        if o['kind'] not in OPINION_KINDS:
            raise ValueError('unknown opinion kind')
        if not str(o.get('source') or '').strip() or not _DAY.fullmatch(str(o.get('date') or '')[:10]):
            dropped += 1  # an opinion with no source or date is not shown
            continue
        row = dict(id=o['id'], kind=o['kind'], text=o['text'], source=o['source'], date=o['date'][:10],
                   is_opinion=True, actions=OPINION_ACTIONS,
                   note=LEFT_LIST_NOTE if o['kind'] == 'left_list' else None)
        target = o.get('asset_class')
        if target is not None and not isinstance(target, str):
            raise ValueError('asset_class must be text')
        if target is not None:
            # A view about one kind of holding is only useful beside his own plan's number.
            if target not in by_class or target == LEFT_OUT:
                continue
            row.update(asset_class=target, have=by_class[target]['have'], plan=by_class[target]['plan'])
        out.append(row)
    return out, dropped


def plan_state(*, authorize, read_answers, read_mixes, read_choice, read_holdings, read_opinions):
    """read_answers() -> {question key: his answer}
    read_mixes() -> [] or two or three of {'id', 'name', 'shares': {kind of holding: whole percent}, 'gives_up': text}
    read_choice() -> None or {'mix_id', 'chosen_on': 'YYYY-MM-DD'}, saved only from choose_mix()
    read_holdings() -> [{'asset_class', 'percent'}]; called only once his plan exists
    read_opinions() -> [{'id', 'kind', 'text', 'source', 'date', 'asset_class': optional}]

    Returns {'stage', 'questions': [{'key', 'text', 'choices', 'answer'}], 'answered', 'next_question',
             'mixes': offered mixes while choosing, else [], 'note',
             'decisions': {'goals': {key: answer} or None, 'plan': {'mix_id', 'name', 'shares', 'chosen_on'} or None},
             'comparison': rows or None, 'comparison_note',
             'opinions': [...], 'opinions_hidden': how many had no source or date}
    """
    _owner(authorize)
    answers = _answers(read_answers)
    questions = [dict(key=q['key'], text=q['text'], choices=q['choices'], answer=answers.get(q['key'])) for q in QUESTIONS]
    todo = [k for k in KEYS if k not in answers]
    stage, mixes, plan, comparison, note = 'questions', [], None, None, None
    if not todo:
        mixes = _mixes(read_mixes)
        choice = read_choice()
        _personal(choice)
        stage, note = ('choose_mix', None) if mixes else ('goals_saved', NEXT_NOTE)
        if choice is not None:
            chosen = [m for m in mixes if m['id'] == _need(choice, 'mix_id')['mix_id']]
            if not chosen or not _DAY.fullmatch(str(choice.get('chosen_on') or '')[:10]):
                raise ValueError('choice does not match an offered mix')
            plan = dict(mix_id=chosen[0]['id'], name=chosen[0]['name'], shares=dict(chosen[0]['shares']),
                        chosen_on=choice['chosen_on'][:10])
            stage, mixes = 'plan', []
    comparison_note = NO_COMPARISON
    if plan is not None:
        held = _held(read_holdings)
        if held is None:
            comparison_note = 'Nothing to compare yet. No holdings are on record.'
        else:
            comparison, comparison_note = _compare(held, plan['shares']), STOCK_NOTE
    opinions, hidden = _opinions(read_opinions, comparison)
    return dict(stage=stage, questions=questions, answered=len(KEYS) - len(todo), next_question=todo[0] if todo else None,
                mixes=[dict(id=m['id'], name=m['name'], shares=dict(m['shares']), gives_up=m['gives_up'].strip()) for m in mixes],
                note=note, decisions=dict(goals=dict(answers) if not todo else None, plan=plan),
                comparison=comparison, comparison_note=comparison_note, opinions=opinions, opinions_hidden=hidden)


def answer(answers, key, text):
    """He speaks or types an answer, or taps a choice. Returns the new answers for the caller to save."""
    if key not in KEYS:
        raise ValueError('unknown question')
    if not isinstance(text, str) or not text.strip():
        raise ValueError('answer required')
    if len(text.strip()) > MAX_ANSWER:
        raise ValueError('answer too long')
    if answers is not None and not isinstance(answers, dict):
        raise ValueError('answers must be a dictionary')
    return dict(answers or {}, **{key: text.strip()})


def choose_mix(mixes, mix_id, *, on):
    """Only for Taylor's own tap. Returns {'mix_id', 'chosen_on'} for the caller to save.
    Choosing again later replaces it. Nothing is bought, sold or moved."""
    if not isinstance(on, str) or not _DAY.fullmatch(on[:10]):
        raise ValueError('day required')
    if mix_id not in [m['id'] for m in _mixes(lambda: mixes)]:
        raise ValueError('not an offered mix')
    return dict(mix_id=mix_id, chosen_on=on[:10])
