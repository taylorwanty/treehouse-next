"""Unmounted Punch reader. The Morning Briefing laid out in its three groups.

Work side only: never call this from a Caesar route. A record marked for the
personal side is refused, so nothing crosses.

It writes no Briefing and fetches nothing. The Briefing is the existing
morning routine; this takes what that routine and Punch's other readers
already hold for one day and decides what goes under which heading.

Rules (Dec 24 prototype, "Morning Briefing"; spec/work.md, section 2):
- Three groups, always in this order: Funded companies, Your portfolio, Other
  stories. A group with nothing in it is left out.
- Nothing is listed twice. The groups are filled in order, and what an earlier
  group already shows is not shown again: a company is one row under Funded
  companies however many newsletters carried its round, the story of that
  round is not repeated lower down, and a portfolio story is not repeated
  under Other stories.
- Your portfolio is what the portfolio news rules already chose: his own
  companies' stories, then big changes at colleagues' companies. A routine
  story at a colleague's company stays behind its one tap; it does not come
  back under Other stories.
- A day with no Briefing has no page, not an empty one.
- Opening the Briefing counts as reading it. Nothing is saved here: the
  change is handed back for the caller to save.
"""
import re
from datetime import date, datetime

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

SECTIONS = ('funded', 'portfolio', 'other')
LABELS = {'funded': 'Funded companies', 'portfolio': 'Your portfolio', 'other': 'Other stories'}
WHY = ('same_company', 'round_shown_above', 'story_shown_above', 'portfolio_rules')


def _day(text):
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise ValueError('invalid date')
    return text


def _time(text):
    """'YYYY-MM-DDTHH:MM', phone local time, as DATA_SHAPES.md writes a time."""
    if not isinstance(text, str) or len(text) != 16 or text[10] != 'T':
        raise ValueError('invalid time')
    datetime.strptime(text, '%Y-%m-%dT%H:%M')
    return text


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _plain(title):
    """A headline as letters and digits only, lower case, to spot the same one twice."""
    return re.sub(r'[^a-z0-9]+', ' ', _text(title).lower()).strip()


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if not isinstance(r, dict):
            raise ValueError('a record must be a dictionary')
        if r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _is_round(story):
    return _text(story.get('kind')).lower() == 'funding' or story.get('big') == 'funding'


def _funded(rows, dropped):
    """One row per company, in the Briefing's order; a second mention adds its source."""
    out, by_company = [], {}
    for f in rows:
        _work(f)
        company, name = f['company_id'], _text(f['name'])
        if not name:
            raise ValueError('a funded company needs a name')
        source = _text(f.get('source')) or None
        stories = list(f.get('story_ids') or ())
        if company in by_company:
            row = by_company[company]
            if source and source not in row['sources']:
                row['sources'].append(source)
            row['story_ids'] += [s for s in stories if s not in row['story_ids']]
            dropped.append(dict(id=f.get('id'), section='funded', why='same_company'))
            continue
        size, lead = _text(f.get('round')) or None, _text(f.get('lead')) or None
        line = ' \u00b7 '.join(p for p in (size, lead and 'Led by %s' % lead) if p) or None
        row = dict(company_id=company, name=name, round=size, lead=lead, line=line,
                   sources=[source] if source else [], story_ids=stories)
        by_company[company] = row
        out.append(row)
    return out


def _story(s, section):
    sources = [_text(x.get('source')) for x in s.get('sources') or () if _text(x.get('source'))]
    if not sources and _text(s.get('source')):
        sources = [_text(s['source'])]
    row = dict(id=s['id'], title=_text(s['title']), company_id=s.get('company_id'),
               source=sources[0] if sources else None, sources=sources)
    if section == 'portfolio':
        row.update(company=s.get('company'), manager=s.get('manager'), big=s.get('big'), label=s.get('label'))
    else:
        row['kind'] = _text(s.get('kind')) or None
    if not row['title']:
        raise ValueError('a story needs a title')
    return row


def _lay_out(got):
    """Fills the three groups in order. Returns (rows by section, what was left out and why)."""
    dropped = []
    funded = _funded(got.get('funded') or (), dropped)
    funded_ids = {f['company_id'] for f in funded}
    shown = {i for f in funded for i in f['story_ids']}
    titles = set()

    def repeat(s):
        """Why this story is already on the page, or None."""
        if s['id'] in shown or _plain(s['title']) in titles:
            return 'story_shown_above'
        if s.get('company_id') in funded_ids and _is_round(s):
            return 'round_shown_above'
        return None

    def keep(s, section, rows):
        why = repeat(s)
        if why:
            dropped.append(dict(id=s['id'], section=section, why=why))
            return
        shown.add(s['id'])
        titles.add(_plain(s['title']))
        rows.append(_story(s, section))

    news = got.get('portfolio') or {}
    if not isinstance(news, dict):
        raise ValueError('portfolio must be a dictionary')
    portfolio = []
    for s in list(news.get('yours') or ()) + list(news.get('colleagues_big') or ()):
        _work(s)
        keep(s, 'portfolio', portfolio)

    held = set(got.get('portfolio_ids') or ())
    other = []
    for s in got.get('stories') or ():
        _work(s)
        if s.get('company_id') is not None and s['company_id'] in held and s['id'] not in shown:
            # The portfolio rules have already decided about this company's news.
            dropped.append(dict(id=s['id'], section='other', why='portfolio_rules'))
            continue
        keep(s, 'other', other)
    return dict(funded=funded, portfolio=portfolio, other=other), dropped


def _count(n, one, many):
    return '%d %s' % (n, one if n == 1 else many)


def _lines(counts, read):
    """(the Home card's line, the midday line while it is unread)."""
    parts = []
    if counts['funded']:
        parts.append('%d funded' % counts['funded'])
    if counts['portfolio']:
        parts.append('%d on your portfolio' % counts['portfolio'])
    if not parts and counts['other']:
        parts.append(_count(counts['other'], 'story', 'stories'))
    line = 'Read' if read else ', '.join(parts) or None
    unread = None
    if not read:
        unread = ' \u00b7 '.join(['Not read yet'] + (
            [_count(counts['funded'], 'funded company', 'funded companies')] if counts['funded'] else []))
    return line, unread


def _nothing(day):
    return dict(day=day, side='work', agent='punch', ran=False, published=False, published_at=None,
                read=None, read_at=None, sections=[], counts=dict(funded=0, portfolio=0, other=0),
                routine_count=0, lead_story=None, line=None, unread_line=None, dropped=[])


def _page(read_briefing, day):
    got = read_briefing(_day(day))
    if got is None:
        return _nothing(day)
    _work(got)
    if got.get('day') != day:
        raise ValueError('the Briefing is for another day')
    published = _time(got['published_at'])
    read_at = got.get('read_at')
    if read_at is not None and _time(read_at) < published:
        raise ValueError('read before it was published')
    rows, dropped = _lay_out(got)
    counts = {key: len(rows[key]) for key in SECTIONS}
    routine = (got.get('portfolio') or {}).get('routine_count') or 0
    if isinstance(routine, bool) or not isinstance(routine, int) or routine < 0:
        raise ValueError('routine_count must be a whole number')
    lead = None
    for key in SECTIONS:
        if rows[key]:
            first = rows[key][0]
            lead = (first['story_ids'][0] if first['story_ids'] else None) if key == 'funded' else first['id']
            break
    line, unread = _lines(counts, read_at is not None)
    return dict(day=day, side='work', agent='punch', ran=True, published=True, published_at=published,
                read=read_at is not None, read_at=read_at,
                sections=[dict(key=key, label=LABELS[key], rows=rows[key]) for key in SECTIONS if rows[key]],
                counts=counts, routine_count=routine, lead_story=lead, line=line, unread_line=unread,
                dropped=dropped)


def briefing(*, authorize, read_briefing, day):
    """read_briefing(day) -> None when no Briefing ran that day, or {
         'day': the same day, 'published_at': time, 'read_at': time or None,
         'funded': [{'id', 'company_id', 'name', 'round': text such as '$18M Series A',
                     'lead': the lead investor's name or None, 'source',
                     'story_ids': ids of the stories that are this round's news}],
         'portfolio': what portfolio_news.portfolio_news() returned for the day:
                      {'yours': [story], 'colleagues_big': [story], 'routine_count': int},
         'portfolio_ids': the company id of every portfolio company, his and colleagues',
         'stories': [{'id', 'title', 'source', 'kind': text such as 'Funding' or 'Defense',
                      'company_id': id or None}]}      the day's other work stories
    Every list is in the order the Briefing has it. day: 'YYYY-MM-DD'.

    Returns {'day', 'side': 'work', 'agent': 'punch', 'ran': bool,
             'published': bool, 'read': bool (None when none ran), 'published_at', 'read_at',
             'sections': [{'key': 'funded' | 'portfolio' | 'other', 'label', 'rows': [...]}],
                         in that order, without the empty ones
             'counts': {'funded', 'portfolio', 'other'}, 'routine_count': int,
             'lead_story': the id of the first story on the page, or None,
             'line': '2 funded, 3 on your portfolio', or 'Read', or None,
             'unread_line': 'Not read yet \u00b7 2 funded companies', or None once read,
             'dropped': [{'id', 'section', 'why': one of WHY}]}    what was not listed twice
    funded row: {'company_id', 'name', 'round', 'lead', 'line', 'sources': [names], 'story_ids'}
    portfolio row: {'id', 'title', 'company_id', 'company', 'manager', 'big', 'label', 'source', 'sources'}
    other row: {'id', 'title', 'company_id', 'kind', 'source', 'sources'}
    'published' and 'read' are what work_rhythm.py's reader is asked for.
    """
    try:
        _owner(authorize)
        return _page(read_briefing, day)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def open_briefing(*, authorize, read_briefing, day, now):
    """Taylor opens the Briefing for `day`. now: 'YYYY-MM-DDTHH:MM', phone local time.
    Returns {'page': as briefing() returns, shown as read,
             'change': {'mark': 'read', 'day', 'read_at': now, 'side': 'work', 'agent': 'punch'}
                       for the caller to save, or None when it was already read or none ran}.
    The first time he opened it stays: opening it again changes nothing."""
    try:
        _owner(authorize)
        _time(now)
        page = _page(read_briefing, day)
        if not page['ran'] or page['read']:
            return dict(page=page, change=None)
        if now < page['published_at']:
            raise ValueError('opened before it was published')
        page.update(read=True, read_at=now, unread_line=None, line='Read')
        return dict(page=page, change=dict(mark='read', day=day, read_at=now, side='work', agent='punch'))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
