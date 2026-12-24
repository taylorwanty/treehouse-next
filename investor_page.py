"""Unmounted Punch reader. An investor's page: who Taylor knows there, our portfolio, colleagues, recent deals.

Work side only: never call this from a Caesar route. It reads nothing itself;
every list comes from Punch's readers. A record marked personal is refused.

Rules (Dec 24 prototype, "Investor" page, and the design review):
- "Who you know there" lists only people Taylor has been in contact with, most
  recent first, each with its source. Someone on record he has never contacted
  is counted, not listed. With no one, the page says so and offers "Ask Punch
  for a way in"; nothing is asked or sent from here.
- "In our portfolio" lists the portfolio companies this investor backs and whose
  each one is: "Yours", or the relationship manager and their office.
- "Colleagues who know them" lists only relationships on record. A colleague
  whose company shares the investor is not listed there; that company already
  shows under the portfolio.
- "Recent deals" are the funding rounds this investor took part in, newest
  first, lead rounds marked. Older ones are counted, not shown.
- A section with nothing in it is left off, except "Who you know there" and
  "Recent deals", which say plainly that there is nothing.
"""
import re
from datetime import date

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

RECENT_DAYS = 180   # a round older than this is counted, not shown; guessed, see ASSUMPTIONS.md
MAX_DEALS = 5
ROLES = ('lead', 'participant')
ORDER = ('know', 'portfolio', 'colleagues', 'recent_deals')
YOURS = 'Yours'
NO_ONE = 'No one yet.'
NO_DEALS = 'No deals on record in the last %d days.'
WAY_IN = 'Ask Punch for a way in'


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def _day(value):
    if not isinstance(value, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return day


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _key(name):  # the same key tools/firm_list_import.py, colleagues.py and portfolio_news.py make
    if not isinstance(name, str) or not name.strip():
        raise ValueError('a name is needed')
    key = re.sub(r'[\W_]+', '-', name.casefold()).strip('-')  # letters and digits of any alphabet
    if not key:
        raise ValueError('a name is needed')
    return key


def _know(read_contacts, investor_id, now):
    """Returns (people he has been in contact with, how many others are on record)."""
    rows, seen, never = [], set(), 0
    for c in read_contacts():
        _work(c)
        if c.get('investor_id') != investor_id:
            continue
        name = _text(c.get('name'))
        if not name:
            raise ValueError('a contact needs a name')
        ident = c.get('id')
        if ident is None:
            # No id on record: two people with one name are both kept, the second as 'name-2'.
            ident, n = _key(name), 1
            while ident in seen:
                n += 1
                ident = '%s-%d' % (_key(name), n)
        elif ident in seen:
            raise ValueError('duplicate contact')
        seen.add(ident)
        last = c.get('last_contact')
        if last is None:
            never += 1
            continue
        days = (now - _day(last)).days
        if days < 0:
            raise ValueError('last contact is in the future')
        if not _text(c.get('source')):
            raise ValueError('a contact needs its source')
        rows.append(dict(id=ident, name=name, title=_text(c.get('title')) or None, last_contact=last,
                         days_since=days, source=_text(c['source'])))
    rows.sort(key=lambda r: (r['name'], str(r['id'])))
    rows.sort(key=lambda r: r['last_contact'], reverse=True)
    return rows, never


def _colleagues(read_colleagues, investor_id, today):
    """Returns ({colleague key: office}, the colleagues who know this investor)."""
    offices, rows = {}, []
    for c in read_colleagues():
        _work(c)
        key = _key(c['name'])
        if key in offices:
            raise ValueError('duplicate colleague')
        offices[key] = _text(c.get('office')) or None
        found = False
        for k in c.get('knows') or ():
            _work(k)
            if k.get('investor_id') != investor_id:
                continue
            if found:
                raise ValueError('duplicate investor')
            found = True
            if not _text(k.get('source')) or not k.get('as_of'):
                raise ValueError('a known investor needs a source and a date')
            _day(k['as_of'])
            if k['as_of'] > today:
                raise ValueError('a relationship is dated in the future')
            rows.append(dict(id=key, name=_text(c['name']), office=offices[key], source=_text(k['source']),
                             as_of=k['as_of']))
    rows.sort(key=lambda r: r['id'])
    rows.sort(key=lambda r: r['as_of'], reverse=True)
    return offices, rows


def _portfolio(read_portfolio, investor_id, offices):
    out = {}
    for row in read_portfolio():
        _work(row)
        if row.get('investor_id') != investor_id:
            continue
        key = _key(row['name'])
        manager = row.get('manager')
        if manager is not None and not _text(manager):
            raise ValueError('manager must be a name or None')
        mkey = _key(manager) if manager else None
        if key in out:
            if (out[key]['manager'] or {}).get('id') != mkey:
                raise ValueError('two relationship managers for one company')
            continue  # the same line twice
        if row.get('as_of') is not None:
            _day(row['as_of'])
        office = offices.get(mkey)
        name = _text(manager) if manager else None
        out[key] = dict(id=key, name=_text(row['name']), yours=mkey is None,
                        label=YOURS if mkey is None else ('%s \u00b7 %s' % (name, office) if office else name),
                        manager=None if mkey is None else dict(id=mkey, name=name, office=office),
                        source=row.get('source'), as_of=row.get('as_of'))
    return sorted(out.values(), key=lambda c: c['id'])


def _deals(read_fundings, investor_id, now, recent_days, limit):
    """Returns (rounds to show, how many older ones were left off)."""
    rows, seen = [], set()
    for f in read_fundings():
        _work(f)
        if f['id'] in seen:
            raise ValueError('duplicate funding id')
        seen.add(f['id'])
        if f.get('kind', 'round') != 'round':
            continue  # a new fund is news about the investor, not a deal
        mine = [i for i in f.get('investors') or () if i.get('id') == investor_id]
        _work(*mine)
        if not mine:
            continue
        if len(mine) > 1:
            raise ValueError('an investor is listed twice on one round')
        role = mine[0].get('role', 'participant')
        if role not in ROLES:
            raise ValueError('unknown role')
        age = (now - _day(f['announced'])).days
        if age < 0:
            continue  # dated in the future: not shown and not counted
        rows.append(dict(funding_id=f['id'], company_id=f.get('company_id'), name=_text(f.get('name')),
                         round=_text(f.get('round')) or None, role=role, lead=role == 'lead',
                         announced=f['announced'], source=_text(f.get('source')) or None, _age=age))
    rows.sort(key=lambda r: str(r['funding_id']))
    rows.sort(key=lambda r: r['announced'], reverse=True)
    recent = [r for r in rows if r['_age'] <= recent_days]
    shown = recent[:limit]
    for r in rows:
        del r['_age']
    return shown, len(rows) - len(shown)


def investor_page(*, authorize, read_investor, read_contacts, read_colleagues, read_portfolio, read_fundings,
                  investor_id, today, recent_days=RECENT_DAYS, limit=MAX_DEALS):
    """read_investor(investor_id) -> None, or {'id', 'name', 'about': text or None, 'note': text or None}
        'note' is Punch's one line ("Three hardware deals since October."), shown as given.
    read_contacts() -> [{'id': optional, 'name', 'title': optional, 'investor_id',
                         'last_contact': 'YYYY-MM-DD' or None, 'source'}]              Taylor's own contacts
    read_colleagues() -> [{'name', 'office', 'knows': [{'investor_id', 'investor', 'source', 'as_of'}]}]
    read_portfolio() -> the firm list rows: [{'name', 'investor_id', 'manager': name or None, 'source', 'as_of'}]
    read_fundings() -> [{'id', 'company_id', 'name', 'round', 'announced': 'YYYY-MM-DD', 'source',
                         'kind': 'round' (default) or 'fund',
                         'investors': [{'id', 'name', 'role': 'lead'|'participant'}]}]
    today: 'YYYY-MM-DD', phone local date.

    Returns None when the investor is not on record, else
    {'id', 'name', 'side': 'work', 'agent': 'punch', 'about', 'note',
     'know': [{'id', 'name', 'title', 'last_contact', 'days_since', 'source'}],   most recent contact first
     'know_note': 'No one yet.' when empty, else None,
     'way_in': {'label', 'needs_taylor': True} when he knows no one, else None,
     'not_contacted': count of people on record there he has never contacted,
     'portfolio': [{'id', 'name', 'yours': bool, 'label', 'manager': {'id', 'name', 'office'} or None,
                    'source', 'as_of'}],                                           by name
     'colleagues': [{'id', 'name', 'office', 'source', 'as_of'}],                  most recently noted first
     'recent_deals': [{'funding_id', 'company_id', 'name', 'round', 'role', 'lead': bool, 'announced',
                       'source'}],                                                 newest first
     'deals_note': text when there are none to show, else None,
     'older_deals': count left off (older than recent_days, or beyond `limit`),
     'sections': the sections to draw, in order}.
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        now = _day(today)
        for value, name in ((recent_days, 'recent_days'), (limit, 'limit')):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(name + ' must be 0 or more')
        if investor_id is None:
            raise ValueError('investor required')
        inv = read_investor(investor_id)
        if inv is None:
            return None
        _work(inv)
        if inv.get('id') != investor_id:
            raise ValueError('reader returned a different investor')
        if not _text(inv.get('name')):
            raise ValueError('an investor needs a name')

        know, never = _know(read_contacts, investor_id, now)
        offices, mates = _colleagues(read_colleagues, investor_id, today)
        portfolio = _portfolio(read_portfolio, investor_id, offices)
        deals, older = _deals(read_fundings, investor_id, now, recent_days, limit)
        parts = dict(know=True, portfolio=bool(portfolio), colleagues=bool(mates), recent_deals=True)
        return dict(id=investor_id, name=_text(inv['name']), side='work', agent='punch',
                    about=_text(inv.get('about')) or None, note=_text(inv.get('note')) or None,
                    know=know, know_note=None if know else NO_ONE,
                    way_in=None if know else dict(label=WAY_IN, needs_taylor=True), not_contacted=never,
                    portfolio=portfolio, colleagues=mates,
                    recent_deals=deals, deals_note=None if deals else NO_DEALS % recent_days, older_deals=older,
                    sections=[name for name in ORDER if parts[name]])
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
