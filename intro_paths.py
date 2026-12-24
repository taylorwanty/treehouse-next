"""Unmounted Punch reader. Ranks ways to reach a newly funded company.

A path is 'confirmed' only when a relationship is on record. A shared investor
alone is never more than 'possible'. Every path carries its source and date.
"""
from datetime import date

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

RANK = {'own_contact': 0, 'colleague_knows': 1, 'shared_investor': 2}


def _day(value):
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def _same(name):
    """A person's name as it is compared: capitals and extra spaces do not make a second person."""
    return ' '.join(name.split()).casefold() if isinstance(name, str) else name


def rank_paths(*, authorize, company, contacts, colleagues, portfolio):
    """company: {'investors': [{'id', 'name', 'role': 'lead'|'participant'}]}
    contacts: [{'name', 'investor_id', 'last_contact', 'source'}]  Taylor's own
    colleagues: [{'name', 'office', 'knows': [{'investor_id', 'source', 'as_of'}]}]
    portfolio: [{'name', 'investor_id', 'manager': colleague name or None, 'source', 'as_of'}]
    Returns paths, best first. Empty list means no known way in.
    A contact with no 'last_contact' has never been contacted and is not a path. A portfolio line
    with no 'as_of' is kept, with as_of None, after the dated ones. The same person for the same
    investor is one path, with the newest date on record.
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        _work(company, *company['investors'])
        _work(*contacts)
        _work(*portfolio)
        for col in colleagues:
            _work(col, *col.get('knows', ()))
        investors = {i['id']: i for i in company['investors']}
        lead_first = lambda inv: 0 if investors[inv]['role'] == 'lead' else 1
        paths, known = [], set()
        for c in contacts:
            inv = c['investor_id']
            if inv in investors and c.get('last_contact') is not None:
                paths.append(dict(kind='own_contact', confirmed=True, investor=investors[inv]['name'],
                                  role=investors[inv]['role'], person=c['name'], via=None,
                                  source=c['source'], as_of=_day(c['last_contact']), _lead=lead_first(inv)))
        for col in colleagues:
            for k in col.get('knows', ()):
                inv = k['investor_id']
                if inv in investors:
                    if k.get('as_of') is None:
                        raise ValueError('a known investor needs a date')
                    known.add((_same(col['name']), inv))
                    paths.append(dict(kind='colleague_knows', confirmed=True, investor=investors[inv]['name'],
                                      role=investors[inv]['role'], person=col['name'], via=None,
                                      source=k['source'], as_of=_day(k['as_of']), _lead=lead_first(inv)))
        for p in portfolio:
            inv, manager = p['investor_id'], p.get('manager')
            # Taylor's own clients are not an introduction path, and a colleague who is
            # already confirmed for this investor is not listed a second time as 'possible'.
            if inv in investors and manager and (_same(manager), inv) not in known:
                paths.append(dict(kind='shared_investor', confirmed=False, investor=investors[inv]['name'],
                                  role=investors[inv]['role'], person=manager, via=p['name'], source=p['source'],
                                  as_of=_day(p['as_of']) if p.get('as_of') is not None else None,
                                  _lead=lead_first(inv)))
        # Newest first; a path with no date sorts after every dated one of its kind.
        paths.sort(key=lambda x: (not x['confirmed'], RANK[x['kind']], x['_lead'],
                                  -int(x['as_of'].replace('-', '')) if x['as_of'] else 0))
        out, seen = [], set()
        for x in paths:
            del x['_lead']
            same = (x['kind'], _same(x['person']), x['investor'], _same(x['via']))
            if same not in seen:  # the newest of each is first, so that is the one kept
                seen.add(same)
                out.append(x)
        return out
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
