"""Unmounted Punch tool. Reads the firm-wide list Taylor exports himself, once.

GATE (Taylor decides): the list is internal company data. It may be imported
only after he has confirmed that work allows it to leave the internal
platform. This tool refuses to run without that confirmation and cannot give
it. There is no connection to the internal platform: the input is the text of
a file he exported by hand.

Work side only, held by Punch only; never call this from a Caesar route. It
opens no file, saves nothing and sends nothing. It returns rows for Taylor to
check; the caller saves them only after he confirms.

Rules (build plan, Dec 24):
- Names only: company, investor and relationship manager. A file with any
  other column is refused whole, so financials or notes cannot ride along.
- Every row keeps the source and the date of the export.
- The same file is not imported twice.
"""
import csv
import io
import re
from datetime import date
from hashlib import sha256

MAX_BYTES = 2_000_000
MAX_ROWS = 20_000
MAX_NAME = 120
COLUMNS = {'company': 'company', 'company name': 'company', 'portfolio company': 'company',
           'investor': 'investor', 'investors': 'investor', 'investor name': 'investor',
           'relationship manager': 'manager', 'relationship_manager': 'manager', 'rm': 'manager', 'manager': 'manager'}
REQUIRED = ('company', 'investor', 'manager')
REASONS = ('no_company', 'not_a_name', 'too_long', 'wrong_cell_count')
_NOT_A_NAME = re.compile(r'[@$%<>{}\[\]\\|=\t\r\n]|https?:|www\.|\d{5,}')


def _day(value):
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _clean(cell):
    return ' '.join(cell.split())


def _key(name):
    return re.sub(r'[\W_]+', '-', name.casefold()).strip('-')  # letters and digits of any alphabet


def _bad(name):
    """Why a cell is not a plain name, or None."""
    if len(name) > MAX_NAME:
        return 'too_long'
    if _NOT_A_NAME.search(name) or name[:1] in '+-\'"' or not any(ch.isalpha() for ch in name):
        return 'not_a_name'
    return None


def import_firm_list(*, authorize, work_allows, text, source, as_of, today, seen_digests=()):
    """work_allows: True only when Taylor has confirmed work allows the list to leave the platform.
    text: the exported file's contents, comma separated, first line the headings:
          company, investor, relationship manager (any order). Several investors
          in one cell are separated by ';'.
    source: where the file came from, in Taylor's words. as_of: the export date.
    seen_digests: digests of files imported before.

    Returns {'held_by': 'punch', 'needs_confirmation': True, 'source', 'as_of', 'digest',
             'rows': [{'name': company, 'investor': name or None, 'investor_id': key or None,
                       'manager': name or None, 'source', 'as_of', 'line'}],
             'companies': count, 'investors': count, 'managers': [names],
             'skipped': [{'line', 'reason'}],   never the cell's contents
             'conflicts': [{'name': company, 'managers': [names]}]}   two managers on file: the company's
                                                                    lines are left out of 'rows' until that is settled
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    if work_allows is not True:
        raise PermissionError('Taylor has not confirmed that work allows this list to leave the internal platform')
    if not isinstance(source, str) or not source.strip():
        raise ValueError('the source is required')
    as_of = _day(as_of)
    if as_of > _day(today):
        raise ValueError('the export date is in the future')
    if not isinstance(text, str):
        raise ValueError('text required')
    raw = text.encode('utf-8')
    if len(raw) > MAX_BYTES:
        raise ValueError('file too large')
    if '\0' in text:
        raise ValueError('not a text file')
    digest = sha256(raw).hexdigest()
    if digest in seen_digests:
        raise ValueError('this file was already imported')

    lines = list(csv.reader(io.StringIO(text.lstrip('\ufeff'), newline='')))
    while lines and not any(c.strip() for c in lines[-1]):
        lines.pop()
    if not lines:
        raise ValueError('empty file')
    if len(lines) - 1 > MAX_ROWS:
        raise ValueError('too many rows')
    heads = [COLUMNS.get(_clean(h).casefold()) for h in lines[0]]
    if None in heads:
        raise ValueError('only company, investor and relationship manager columns are allowed')
    if sorted(heads) != sorted(REQUIRED):
        raise ValueError('the file needs exactly one company, one investor and one relationship manager column')
    at = {name: heads.index(name) for name in REQUIRED}
    source = _clean(source)

    rows, skipped, seen = [], [], set()
    managers = {}  # company key -> {manager key: name as first written}
    names = {}     # company key -> name as first written
    for number, cells in enumerate(lines[1:], start=2):
        if not any(c.strip() for c in cells):
            continue
        if len(cells) != len(heads):
            skipped.append(dict(line=number, reason='wrong_cell_count'))
            continue
        company, manager = _clean(cells[at['company']]), _clean(cells[at['manager']])
        investors = [i for i in (_clean(x) for x in cells[at['investor']].split(';')) if i] or [None]
        if not company:
            skipped.append(dict(line=number, reason='no_company'))
            continue
        why = next((w for w in (_bad(n) for n in [company, manager] + investors if n) if w), None)
        if why:
            skipped.append(dict(line=number, reason=why))
            continue
        ck = _key(company)
        names.setdefault(ck, company)
        if manager:
            managers.setdefault(ck, {}).setdefault(_key(manager), manager)
        for investor in investors:
            ik = _key(investor) if investor else None
            if (ck, ik) in seen:
                continue  # the same pair listed twice
            seen.add((ck, ik))
            rows.append(dict(name=names[ck], investor=investor, investor_id=ik, manager=None,
                             source=source, as_of=as_of, line=number, _company=ck))

    conflicts = [dict(name=names[ck], managers=sorted(m.values())) for ck, m in managers.items() if len(m) > 1]
    conflicts.sort(key=lambda c: c['name'].casefold())
    with_investor = {r['_company'] for r in rows if r['investor']}
    kept = []
    for r in rows:
        ck = r.pop('_company')
        if r['investor'] is None and ck in with_investor:
            continue  # a blank investor row adds nothing once the company has one
        m = managers.get(ck, {})
        if len(m) > 1:
            continue  # two managers on file: listed under 'conflicts' and not handed on, because a
            # row with no manager means "Taylor's own" to everything that reads these rows
        r['manager'] = next(iter(m.values())) if len(m) == 1 else None
        kept.append(r)
    return dict(held_by='punch', needs_confirmation=True, source=source, as_of=as_of, digest=digest, rows=kept,
                companies=len({_key(r['name']) for r in kept}),
                investors=len({r['investor_id'] for r in kept if r['investor_id']}),
                managers=sorted({r['manager'] for r in kept if r['manager']}, key=str.casefold),
                skipped=skipped, conflicts=conflicts)
