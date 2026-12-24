"""Unmounted Caesar reader. Loyalty balances, card credits that end, and reminders.

Personal side only: never call this from a Punch route.

Rules (Taylor, Dec 24):
- Read-only. Nothing is booked, redeemed, bought or moved. Every reminder and
  comparison is a suggestion that waits for Taylor.
- Balances come from what he tells Caesar or a screenshot, so each one shows
  its source and date, and an old one is marked as possibly out of date.
- A credit that is unused, or partly used, gets a reminder before it ends.
- Comparing points with cash shows the numbers. It ranks; it does not choose.
- A balance shows points or miles only. No dollar value is worked out or
  guessed. One appears only for a balance Taylor has given Caesar a rate for,
  and then it says the rate and the day he gave it (Taylor, Dec 24).
"""
from datetime import date

KINDS = ('card_points', 'hotel_points', 'airline_miles')
SOURCES = ('told', 'screenshot')
REMIND_AT = (30, 7, 1)   # days before a credit ends
SOON_DAYS = 30
STALE_DAYS = 90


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


def _date(text):
    if not isinstance(text, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise ValueError('invalid date')
    return day


def _whole(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError('%s must be a whole number, 0 or more' % name)
    return value


def _personal(*records):
    """A record marked for the work side is refused, so nothing crosses. No mark means personal."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'personal') != 'personal':
            raise ValueError('personal records only')


def _worth(balance, points, now):
    """{'about_cents', 'cents_per_1000', 'given_on'} from Taylor's own rate, or None with no rate."""
    rate = balance.get('taylor_rate')
    if rate is None:
        return None
    _personal(rate)
    per = _whole(rate['cents_per_1000'], 'cents_per_1000')
    if per == 0:
        raise ValueError('a rate must be more than 0')
    if _date(rate['given_on']) > now:
        raise ValueError('rate dated in the future')
    return dict(about_cents=points * per // 1000, cents_per_1000=per, given_on=rate['given_on'])


def credit_state(credit, today):
    """credit: {'amount_cents': int or None, 'used_cents': int, 'ends': 'YYYY-MM-DD', 'marked_used': bool}
    amount_cents None is a perk with no dollar value, such as a free night.
    Returns {'state': 'used' | 'ended' | 'ends_soon' | 'open', 'left_cents': int or None, 'days_left': int}."""
    _personal(_need(credit, 'ends'))
    now, ends = _date(today), _date(credit['ends'])
    amount = credit.get('amount_cents')
    used = _whole(credit.get('used_cents', 0), 'used_cents')
    left = None
    if amount is not None:
        if used > _whole(amount, 'amount_cents'):
            raise ValueError('used more than the credit')
        left = amount - used
    days = (ends - now).days
    if credit.get('marked_used') is True or left == 0:
        state, left = 'used', (0 if left is not None else None)
    elif days < 0:
        state = 'ended'
    else:
        state = 'ends_soon' if days <= SOON_DAYS else 'open'
    return dict(state=state, left_cents=left, days_left=days)


def reminder_due(credit, today):
    """True when a reminder should be offered today. One reminder per step (30, 7 and 1
    days before the end). credit['last_reminded'] is the date of the last one, or None.
    A step missed while Caesar was off is caught up once, not once per missed step."""
    s = credit_state(credit, today)
    if s['state'] in ('used', 'ended'):
        return False
    passed = [n for n in REMIND_AT if s['days_left'] <= n]
    if not passed:
        return False
    last = credit.get('last_reminded')
    if last is None:
        return True
    left_then = (_date(credit['ends']) - _date(last)).days
    return left_then > min(passed)


def points_perks(*, authorize, read_balances, read_credits, today):
    """read_balances() -> [{'id', 'program', 'kind', 'balance': int, 'as_of': date, 'source': 'told' | 'screenshot',
                         'taylor_rate': {'cents_per_1000': int, 'given_on': date} or None}]
    'taylor_rate' is what Taylor told Caesar 1,000 points are worth to him (1500 is 1.5 cents a point).
    read_credits() -> [{'id', 'name', 'card', 'amount_cents', 'used_cents', 'ends', 'marked_used',
                        'last_reminded': date or None, 'benefit_checked': date the card's own page was checked, or None}]

    Returns {'credits': [{'id', 'name', 'card', 'state', 'left_cents', 'days_left', 'ends', 'benefit_checked'}],
             'ending_soon': count, 'reminders': [{'credit_id', 'days_left', 'ends', 'needs_taylor': True}],
             'balances': [{'id', 'program', 'kind', 'balance', 'as_of', 'source', 'stale': bool,
                           'worth': None, or {'about_cents', 'cents_per_1000', 'given_on'} from his rate}]}
    Credits: ending soonest first, then used, then ended.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    now = _date(today)
    credits, reminders, seen = [], [], set()
    for c in _rows(read_credits(), 'credits'):
        if _need(c, 'id', 'name', 'card', 'ends')['id'] in seen:
            raise ValueError('duplicate credit')
        seen.add(c['id'])
        if c.get('benefit_checked'):
            _date(c['benefit_checked'])
        s = credit_state(c, today)
        credits.append(dict(id=c['id'], name=c['name'], card=c['card'], ends=c['ends'],
                            benefit_checked=c.get('benefit_checked'), **s))
        if reminder_due(c, today):
            reminders.append(dict(credit_id=c['id'], days_left=s['days_left'], ends=c['ends'], needs_taylor=True))
    rank = {'ends_soon': 0, 'open': 0, 'used': 1, 'ended': 2}
    credits.sort(key=lambda c: (rank[c['state']], c['ends'], str(c['id'])))
    reminders.sort(key=lambda r: (r['days_left'], str(r['credit_id'])))

    balances, seen = [], set()
    for b in _rows(read_balances(), 'balances'):
        _personal(_need(b, 'id', 'program', 'kind', 'balance', 'as_of', 'source'))
        if b['id'] in seen:
            raise ValueError('duplicate balance')
        seen.add(b['id'])
        if b['kind'] not in KINDS or b['source'] not in SOURCES:
            raise ValueError('unknown balance kind or source')
        age = (now - _date(b['as_of'])).days
        if age < 0:
            raise ValueError('balance dated in the future')
        points = _whole(b['balance'], 'balance')
        balances.append(dict(id=b['id'], program=b['program'], kind=b['kind'], balance=points,
                             as_of=b['as_of'], source=b['source'], stale=age > STALE_DAYS,
                             worth=_worth(b, points, now)))
    balances.sort(key=lambda b: (KINDS.index(b['kind']), str(b['id'])))
    return dict(credits=credits, ending_soon=sum(c['state'] == 'ends_soon' for c in credits),
                reminders=reminders, balances=balances)


def compare(cash_cents, options, balances):
    """Points or cash for one trip cost. Shows the numbers; Taylor decides and books it himself.
    options: [{'balance_id', 'points': int, 'fees_cents': int}]   what each program would charge
    balances: the 'balances' list from points_perks()
    Returns {'cash_cents', 'options': [{'balance_id', 'program', 'points', 'fees_cents',
             'cents_per_point': to one decimal, 'enough': bool, 'short_by': int, 'as_of', 'stale'}],
             'needs_taylor': True}, best value per point first. An option that saves nothing is left out.
    """
    cash = _whole(cash_cents, 'cash_cents')
    _personal(*_rows(balances, 'balances'))
    _personal(*_rows(options, 'options'))
    have = {_need(b, 'id', 'program', 'balance', 'as_of')['id']: b for b in balances}
    rows = []
    for o in options:
        key = _need(o, 'balance_id', 'points')['balance_id']
        b = have.get(key) if isinstance(key, (str, int)) else None
        if b is None:
            raise ValueError('unknown balance')
        points, fees = _whole(o['points'], 'points'), _whole(o.get('fees_cents', 0), 'fees_cents')
        if points == 0:
            raise ValueError('points must be more than 0')
        saved = cash - fees
        if saved <= 0:
            continue
        rows.append(dict(balance_id=b['id'], program=b['program'], points=points, fees_cents=fees,
                         cents_per_point=round(saved / points, 1), enough=b['balance'] >= points,
                         short_by=max(0, points - b['balance']), as_of=b['as_of'], stale=b['stale'],
                         _value=saved / points))
    rows.sort(key=lambda r: (-r['_value'], str(r['balance_id'])))
    for r in rows:
        del r['_value']
    return dict(cash_cents=cash, options=rows, needs_taylor=True)
