"""Unmounted Punch helper. Automatic Prospects from the funding list.

Work side only: never call this from a Caesar route.

Rules (Taylor, Dec 24):
- Every round is recorded in "All fundings", even outside his area. Only good
  fits become Prospects.
- Punch adds a company by himself when its round is pre-seed through Series D
  and it is on the West Coast. Anything else Taylor can still add by hand.
- Each prospect shows who added it, Punch or Taylor, and when.
- Taylor can remove any of them. A company he removed is not added again
  automatically.
- Nothing here writes or contacts anyone. Each function returns the records
  for the caller to save.
"""
import re
from datetime import date, datetime

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

AUTO_STAGES = ('pre_seed', 'seed', 'series_a', 'series_b', 'series_c', 'series_d')
LATER_STAGES = ('series_e', 'series_f', 'series_g', 'series_h', 'growth', 'ipo')
# Taylor, Dec 25: "West Coast" is California, Oregon, Washington, New Mexico and Arizona.
WEST_COAST = ('CA', 'OR', 'WA', 'NM', 'AZ')
# The same five states written in full or the old short way. 'Washington, DC' is not one of them.
STATE_NAMES = {'CALIFORNIA': 'CA', 'CALIF': 'CA', 'OREGON': 'OR', 'ORE': 'OR', 'WASHINGTON': 'WA', 'WASH': 'WA',
               'NEW MEXICO': 'NM', 'N.M': 'NM', 'N. MEX': 'NM', 'ARIZONA': 'AZ', 'ARIZ': 'AZ'}
ADDED_BY = ('punch', 'you')
VIEWS = ('prospects', 'all')
REASONS = ('fits', 'stage_too_late', 'stage_unknown', 'outside_west_coast', 'place_unknown', 'not_a_round')
SKIPS = ('already_a_prospect', 'removed_by_you', 'already_a_client')
NOTE = 'Punch adds West Coast companies from pre-seed to Series D by himself. You can remove any of them.'
ALL_NOTE = 'Every round and new fund is recorded here, even outside your area. Only good fits become Prospects.'
_DAY = re.compile(r'\d{4}-\d{2}-\d{2}')


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _day(value, name):
    if not isinstance(value, str) or not _DAY.fullmatch(value[:10]):
        raise ValueError(name + ' must be YYYY-MM-DD')
    try:
        date.fromisoformat(value[:10])
    except ValueError:
        raise ValueError(name + ' must be a real date, YYYY-MM-DD') from None
    return value[:10]


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def stage_key(text):
    """'Series A', 'series-a', 'Pre-Seed', 'preseed' -> 'series_a', 'pre_seed'. None when not recognized."""
    try:
        key = re.sub(r'[^a-z0-9]+', '_', str(text or '').lower()).strip('_')
        if key.endswith('_round'):
            key = key[:-len('_round')]  # 'Seed round' is the seed stage
        key = {'preseed': 'pre_seed'}.get(key, key)
        return key if key in AUTO_STAGES + LATER_STAGES else None
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def fit(funding):
    """Whether Punch may add this company by himself. Returns (bool, reason from REASONS).
    Unknown stage or place is never guessed: it is not added, and the reason says why."""
    try:
        _work(funding)
        if funding.get('kind', 'round') != 'round':
            return False, 'not_a_round'  # a new investor fund is news, not a prospect
        stage = stage_key(funding.get('stage'))
        if stage is None:
            return False, 'stage_unknown'
        if stage not in AUTO_STAGES:
            return False, 'stage_too_late'
        state = str(funding.get('state') or '').strip().upper()
        if not state:
            return False, 'place_unknown'
        state = STATE_NAMES.get(state.rstrip('.'), state)
        if state not in WEST_COAST:
            return False, 'outside_west_coast'
        return True, 'fits'
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def _fundings(read_fundings):
    rows, seen = [], set()
    for f in read_fundings():
        _work(f)
        if f['id'] in seen:
            raise ValueError('duplicate funding id')
        seen.add(f['id'])
        _day(f['announced'], 'announced')
        rows.append(f)
    rows.sort(key=lambda f: str(f['id']))
    rows.sort(key=lambda f: f['announced'][:10], reverse=True)  # newest first; same day by id
    return rows


def _prospects(read_prospects):
    out = {}
    for p in read_prospects():
        _work(p)
        if p['added_by'] not in ADDED_BY:
            raise ValueError('unknown added_by')
        if p['company_id'] in out:
            raise ValueError('company is in Prospects twice')
        _day(p['added_on'], 'added_on')
        out[p['company_id']] = p
    return out


def propose_adds(*, authorize, read_fundings, read_prospects, read_removed, read_clients, today):
    """read_fundings() -> [{'id', 'company_id', 'name', 'stage', 'state', 'announced': 'YYYY-MM-DD',
                            'round': text such as '$18M Series A', 'source', 'kind': 'round' (default) or 'fund'}]
    read_prospects() -> [{'company_id', 'added_by': 'punch'|'you', 'added_on': 'YYYY-MM-DD'}]
    read_removed() -> company ids Taylor removed from Prospects
    read_clients() -> company ids that are already clients

    Returns {'add': [{'company_id', 'name', 'added_by': 'punch', 'added_on': today, 'funding_id', 'round', 'source'}],
             'skipped': [{'funding_id', 'company_id', 'reason'}]}
    One record per company, from its newest round. The caller saves 'add'; this changes nothing.
    """
    try:
        _owner(authorize)
        today = _day(today, 'today')
        have = _prospects(read_prospects)
        removed, clients = set(read_removed()), set(read_clients())
        add, skipped, taken = [], [], set()
        for f in _fundings(read_fundings):
            company = f.get('company_id')
            if company is None or company in taken:
                if company is None:
                    skipped.append(dict(funding_id=f['id'], company_id=None, reason='not_a_round'))
                continue  # an older round of a company already handled
            taken.add(company)
            ok, reason = fit(f)
            if ok:
                reason = ('already_a_prospect' if company in have else 'removed_by_you' if company in removed
                          else 'already_a_client' if company in clients else None)
            if reason:
                skipped.append(dict(funding_id=f['id'], company_id=company, reason=reason))
                continue
            add.append(dict(company_id=company, name=f['name'], added_by='punch', added_on=today,
                            funding_id=f['id'], round=f.get('round'), source=f.get('source')))
        return dict(add=add, skipped=skipped)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def prospects_view(*, authorize, read_fundings, read_prospects, today, view='prospects'):
    """view 'prospects': {'view', 'rows': [{'company_id', 'name', 'added_by', 'added_on', 'added_today', 'round'}],
                          'headline': 'Punch added 2 companies' or None, 'note'}
       rows are newest added first. A prospect with no funding on record still shows, with the name it was saved with.
    view 'all': {'view', 'rows': [{'funding_id', 'company_id', 'name', 'round', 'announced', 'source',
                                   'in_prospects', 'can_add', 'fits', 'reason'}], 'note'}
       every round and fund, newest first. can_add is True for any company not yet in Prospects, good fit or not.
    """
    try:
        _owner(authorize)
        if view not in VIEWS:
            raise ValueError('unknown view')
        today = _day(today, 'today')
        have, fundings = _prospects(read_prospects), _fundings(read_fundings)
        if view == 'all':
            rows = []
            for f in fundings:
                ok, reason = fit(f)
                company = f.get('company_id')
                rows.append(dict(funding_id=f['id'], company_id=company, name=f['name'], round=f.get('round'),
                                 announced=f['announced'][:10], source=f.get('source'), in_prospects=company in have,
                                 can_add=company is not None and reason != 'not_a_round' and company not in have,
                                 fits=ok, reason=reason))
            return dict(view='all', rows=rows, note=ALL_NOTE)
        latest = {}
        for f in fundings:  # newest first, so the first one seen per company is its latest round
            latest.setdefault(f.get('company_id'), f)
        rows = [dict(company_id=c, name=latest[c]['name'] if c in latest else p.get('name'), added_by=p['added_by'],
                     added_on=p['added_on'][:10], added_today=p['added_on'][:10] == today,
                     round=latest[c].get('round') if c in latest else None) for c, p in have.items()]
        rows.sort(key=lambda r: str(r['company_id']))
        rows.sort(key=lambda r: r['added_on'], reverse=True)
        n = sum(r['added_by'] == 'punch' and r['added_today'] for r in rows)
        headline = None if n == 0 else 'Punch added 1 company' if n == 1 else 'Punch added %d companies' % n
        return dict(view='prospects', rows=rows, headline=headline, note=NOTE)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def add_by_hand(prospects, company_id, *, name, today):
    """Taylor taps Add. Any company, good fit or not. Returns the record to save, or None when it is already there."""
    try:
        if company_id is None or not isinstance(name, str) or not name.strip():
            raise ValueError('company required')
        _work(*prospects)
        if any(p['company_id'] == company_id for p in prospects):
            return None
        return dict(company_id=company_id, name=name.strip(), added_by='you', added_on=_day(today, 'today'))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def remove(prospects, company_id, *, at):
    """Taylor taps Remove. Returns {'company_id', 'removed_at', 'restore': the record as it was} for the caller
    to save; the company then goes in the removed list so Punch does not add it again. 'restore' is for Undo."""
    try:
        if not isinstance(at, str) or not at:
            raise ValueError('time required')
        try:
            ok = len(at) == 16 and datetime.fromisoformat(at).isoformat(timespec='minutes') == at
        except ValueError:
            ok = False
        if not ok:
            raise ValueError('the time must be YYYY-MM-DDTHH:MM')
        _work(*prospects)
        found = [p for p in prospects if p['company_id'] == company_id]
        if len(found) != 1:
            raise ValueError('not in Prospects' if not found else 'company is in Prospects twice')
        return dict(company_id=company_id, removed_at=at, restore=dict(found[0]))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
