"""Unmounted Punch reader. Ranks ways to reach a newly funded company.

A path is 'confirmed' only when a relationship is on record. A shared investor
alone is never more than 'possible'. Every path carries its source and date.
"""
from datetime import date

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


def rank_paths(*, authorize, company, contacts, colleagues, portfolio):
    """company: {'investors': [{'id', 'name', 'role': 'lead'|'participant'}]}
    contacts: [{'name', 'investor_id', 'last_contact', 'source'}]  Taylor's own
    colleagues: [{'name', 'office', 'knows': [{'investor_id', 'source', 'as_of'}]}]
    portfolio: [{'name', 'investor_id', 'manager': colleague name or None, 'source', 'as_of'}]
    Returns paths, best first. Empty list means no known way in.
    """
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
        if inv in investors:
            paths.append(dict(kind='own_contact', confirmed=True, investor=investors[inv]['name'],
                              role=investors[inv]['role'], person=c['name'], via=None,
                              source=c['source'], as_of=_day(c['last_contact']), _lead=lead_first(inv)))
    for col in colleagues:
        for k in col.get('knows', ()):
            inv = k['investor_id']
            if inv in investors:
                known.add((col['name'], inv))
                paths.append(dict(kind='colleague_knows', confirmed=True, investor=investors[inv]['name'],
                                  role=investors[inv]['role'], person=col['name'], via=None,
                                  source=k['source'], as_of=_day(k['as_of']), _lead=lead_first(inv)))
    for p in portfolio:
        inv, manager = p['investor_id'], p.get('manager')
        # Taylor's own clients are not an introduction path, and a colleague who is
        # already confirmed for this investor is not listed a second time as 'possible'.
        if inv in investors and manager and (manager, inv) not in known:
            paths.append(dict(kind='shared_investor', confirmed=False, investor=investors[inv]['name'],
                              role=investors[inv]['role'], person=manager, via=p['name'],
                              source=p['source'], as_of=_day(p['as_of']), _lead=lead_first(inv)))
    paths.sort(key=lambda x: (not x['confirmed'], RANK[x['kind']], x['_lead'], x['as_of'] and -int(x['as_of'].replace('-', ''))))
    for x in paths:
        del x['_lead']
    return paths
