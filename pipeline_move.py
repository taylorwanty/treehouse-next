"""Unmounted Punch helper. "Move to pipeline" on a funded company page.

Work side only: never call this from a Caesar route.

Rules (Dec 24 prototype; queued from the build spec's gaps):
- It proposes one new deal at the first stage. Nothing is created here: Taylor
  confirms, and the caller saves the one record confirm_move() hands back.
- A company with a deal already open is not proposed again, whatever is asked.
  The page says "In pipeline" and opens that deal.
- A company he passed on is not proposed again without his say (again=True,
  which only his own tap on the page may set).
- A closed deal does not block a new one: a client can have a second deal.
- The deal is an item in client_items.py's shape, so Pipeline, Act and the
  company page show it with no second kind of record.
"""
import re
from datetime import date

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

FIRST_STAGE = 'intro_call'          # deal_stage.STAGES[0]; tested to agree
OPEN_MOVES = ('you', 'them', 'stalled')
MOVES = OPEN_MOVES + ('done', 'passed')
STATES = ('none', 'open', 'passed')
BUTTONS = dict(none='Move to pipeline', open='In pipeline', passed='You passed on this. Move to pipeline again?')
TITLE = 'New deal'


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def _day(value, name):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError(name + ' must be a date, YYYY-MM-DD')
    try:
        date.fromisoformat(value)
    except ValueError:
        raise ValueError(name + ' must be a real date, YYYY-MM-DD') from None
    return value


def _id(value):
    """A company id as it is compared: a stray space around it does not make a second company."""
    return value.strip() if isinstance(value, str) else value


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(name + ' required')
    return value.strip()


def _deals(read_items, company_id):
    """The company's deals, split into open and passed. Other kinds of item are not deals."""
    open_ids, passed_ids, seen = [], [], set()
    for i in read_items():
        _work(i)
        if i['id'] in seen:
            raise ValueError('duplicate item id')
        seen.add(i['id'])
        if i['move'] not in MOVES:
            raise ValueError('unknown move')
        if i['kind'] != 'deal' or _id(i['company_id']) != company_id:
            continue
        if i['move'] in OPEN_MOVES:
            open_ids.append(i['id'])
        elif i['move'] == 'passed':
            passed_ids.append(i['id'])
    return open_ids, passed_ids


def _state(open_ids, passed_ids):
    return 'open' if open_ids else 'passed' if passed_ids else 'none'


def move_state(*, authorize, read_items, company_id):
    """What the button on the company page says.
    read_items() -> [{'id', 'company_id', 'kind', 'title', 'move', 'stage': deals only}]  (client_items.py's items,
    with deals he passed on still in the list)

    Returns {'company_id', 'state': 'none' | 'open' | 'passed', 'label', 'deal': the open deal's id or None,
             'can_propose': bool, 'needs_his_say': bool}
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        company_id = _text(company_id, 'company_id')
        open_ids, passed_ids = _deals(read_items, company_id)
        state = _state(open_ids, passed_ids)
        return dict(company_id=company_id, state=state, label=BUTTONS[state], deal=open_ids[0] if open_ids else None,
                    can_propose=state != 'open', needs_his_say=state == 'passed')
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def propose_move(*, authorize, read_items, company, today, again=False):
    """company: {'company_id', 'name'}. today: 'YYYY-MM-DD'.
    again: True only when Taylor himself asked to bring back a company he passed on.

    Returns None when the company has a deal open, or when he passed on it and again is not True.
    Otherwise {'company_id', 'name', 'move': 'to_pipeline', 'stage', 'label', 'again': bool,
               'proposed_on', 'needs_confirmation': True}. Nothing is created.
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        if not isinstance(company, dict):
            raise ValueError('company required')
        _work(company)
        company_id, name = _text(company.get('company_id'), 'company_id'), _text(company.get('name'), 'name')
        today = _day(today, 'today')
        if again is not True and again is not False:
            raise ValueError('again must be True or False')
        state = _state(*_deals(read_items, company_id))
        if state == 'open' or (state == 'passed' and again is not True):
            return None
        return dict(company_id=company_id, name=name, move='to_pipeline', stage=FIRST_STAGE,
                    label='Move %s to pipeline' % name, again=state == 'passed', proposed_on=today,
                    needs_confirmation=True)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def confirm_move(*, authorize, read_items, proposal, confirmed, today):
    """After Taylor's tap on Confirm. The items are read again, so a second tap, or a proposal
    left open while the deal was made another way, creates nothing.

    Returns None when he did not confirm or a deal is open by now. Otherwise the one record
    for the caller to save, with no id (the caller gives it one):
    {'company_id', 'kind': 'deal', 'title', 'stage', 'flag': 'active', 'move': 'you', 'opened_on', 'added_by': 'you'}
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        if not isinstance(proposal, dict) or proposal.get('move') != 'to_pipeline' \
                or proposal.get('needs_confirmation') is not True or proposal.get('stage') != FIRST_STAGE:
            raise ValueError('not a move-to-pipeline proposal')
        _work(proposal)
        company_id = _text(proposal.get('company_id'), 'company_id')
        today = _day(today, 'today')
        if confirmed is not True:
            return None
        state = _state(*_deals(read_items, company_id))
        if state == 'open':
            return None
        if state == 'passed' and proposal.get('again') is not True:
            return None  # he passed on it after the proposal was made
        return dict(company_id=company_id, kind='deal', title=TITLE, stage=FIRST_STAGE, flag='active', move='you',
                    opened_on=today, added_by='you')
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
