"""Unmounted Punch reader. Lays out the page Taylor reads before a work meeting.

Work side only: a personal meeting is refused, so nothing here can be called
for Caesar. It writes no text of its own. Punch's reader supplies the goal,
commitments, things to bring up and candidate topics; this function only
checks, trims and orders them.

Rules (Dec 24 design review, meeting page):
- The goal of the meeting sits at the top.
- Open commitments come before talking points. Each keeps who owes it, its
  source and its date. A commitment that is also a task keeps the task's id,
  so it is one record: ticking it anywhere ticks it here.
- One or two topics, each phrased as a question, each with its source and
  date and the reason it fits this meeting. When nothing fits, the section
  is left out. Awkward openers such as layoffs are never offered.
- An empty section is left out. When nothing at all is known, None is
  returned and the page shows no prep rather than an empty one.
"""
from datetime import date, timedelta

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

MAX_TOPICS = 2
MAX_LAST = 3
FRESH_DAYS = 7
OWNERS = ('you', 'them')
ORDER = ('goal', 'open', 'bring_up', 'topics', 'last')
# Kinds Punch's reader may tag a topic with. These are never offered.
# Taylor, Dec 25: layoffs, executive exits, lawsuits, missed targets and personal matters.
AVOID = ('layoffs', 'executive_exit', 'lawsuit', 'missed_targets', 'personal')
# Tags from before his answer, each a case of one of his five; and three he did not name
# (investigation, down_round, missed_payment), kept as never offered: see ASSUMPTIONS.md.
AWKWARD = frozenset(AVOID) | frozenset({'departure', 'death', 'investigation', 'down_round', 'missed_payment'})
# Backstop for an untagged topic. Whole words, lower case.
AWKWARD_WORDS = ('layoff', 'layoffs', 'laid off', 'lay off', 'lay offs', 'laying off', 'lawsuit', 'lawsuits', 'sue', 'sues',
                 'sued', 'suing', 'fired', 'investigation', 'bankruptcy', 'down round', 'passed away',
                 'resigned', 'resigns', 'resignation', 'stepped down', 'steps down', 'stepping down', 'ousted',
                 'missed target', 'missed targets', 'missed its target', 'missed its targets', 'missed their targets',
                 'missed forecast', 'missed its forecast', 'missed plan', 'missed its plan', 'missed quota',
                 'divorce', 'funeral', 'illness', 'diagnosis')


def _day(value):
    if not isinstance(value, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _text(value):
    return value.strip() if isinstance(value, str) else ''


def _is_question(text):
    return text.rstrip('"\u201d\u2019\' ').endswith('?')


def _awkward(topic, question):
    if topic.get('kind') in AWKWARD:
        return True
    words = ' %s ' % ' '.join(''.join(ch if ch.isalnum() else ' ' for ch in question.lower()).split())
    return any(' %s ' % w in words for w in AWKWARD_WORDS)


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def pick_topics(topics, *, today, limit=MAX_TOPICS, fresh_days=FRESH_DAYS):
    """topics: [{'id', 'question', 'source', 'as_of', 'fits': why it fits or None, 'kind': tag or None}]
    Returns (chosen, left_out). chosen is newest first, at most `limit`.
    left_out counts why the others were dropped; it holds no topic text.
    """
    try:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 0 <= limit <= MAX_TOPICS:
            raise ValueError('limit must be 0 to %d' % MAX_TOPICS)
        oldest = (date.fromisoformat(_day(today)) - timedelta(days=fresh_days)).isoformat()
        left = dict(awkward=0, not_a_question=0, no_reason=0, no_source=0, stale=0, over_limit=0)
        good, seen = [], set()
        for t in topics:
            _work(t)
            if t['id'] in seen:
                raise ValueError('duplicate topic id')
            seen.add(t['id'])
            question, as_of = _text(t.get('question')), _day(t['as_of'])
            if _awkward(t, question):
                left['awkward'] += 1
            elif not _is_question(question):
                left['not_a_question'] += 1
            elif not _text(t.get('fits')):
                left['no_reason'] += 1
            elif not _text(t.get('source')):
                left['no_source'] += 1
            elif not oldest <= as_of <= today:
                left['stale'] += 1
            else:
                good.append(dict(id=t['id'], question=question, source=_text(t['source']), as_of=as_of,
                                 fits=_text(t['fits'])))
        good.sort(key=lambda t: t['id'])
        good.sort(key=lambda t: t['as_of'], reverse=True)
        left['over_limit'] = max(0, len(good) - limit)
        return good[:limit], left
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def prepare(*, authorize, read_meeting, meeting_id, today):
    """read_meeting(meeting_id) -> None, or
        {'id', 'side': 'work', 'about': record id such as 'deal:vela',
         'goal': text or None,
         'commitments': [{'id', 'text', 'owner': 'you'|'them', 'made_on', 'source',
                          'closed': bool, 'task_id': id or None}],
         'bring_up': [{'id', 'text', 'done': bool, 'task_id': id or None}],
         'topics': see pick_topics,
         'last': [{'on', 'text'}]}
    today: 'YYYY-MM-DD', phone local date.

    Returns None when the meeting is unknown or there is nothing to show, else
    {'meeting', 'about', 'sections': names of the sections present, top to bottom,
     'goal': text or None,
     'open': [{'id', 'text', 'owner', 'made_on', 'source', 'task_id'}],  yours first, oldest first
     'bring_up': [{'id', 'text', 'done', 'task_id'}],  in the reader's order
     'topics': [{'id', 'question', 'source', 'as_of', 'fits'}],
     'last': [{'on', 'text'}],  newest first, three at most
     'left_out': counts of topics dropped, by reason}.
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        _day(today)
        m = read_meeting(meeting_id)
        if m is None:
            return None
        if m.get('side') != 'work':
            raise ValueError('work meetings only')
        if m.get('id') != meeting_id:
            raise ValueError('reader returned a different meeting')

        open_, seen, tasks = [], set(), set()
        _work(*m.get('last', ()))
        for c in m.get('commitments', ()):
            _work(c)
            if c['owner'] not in OWNERS:
                raise ValueError('unknown commitment owner')
            if c['id'] in seen:
                raise ValueError('duplicate commitment id')
            seen.add(c['id'])
            made_on = _day(c['made_on'])
            if c.get('closed') is True or made_on > today or not _text(c.get('text')):
                continue
            if not _text(c.get('source')):
                raise ValueError('a commitment needs its source')
            task = c.get('task_id')
            if task is not None:
                if task in tasks:
                    raise ValueError('one task, two commitments')
                tasks.add(task)
            open_.append(dict(id=c['id'], text=_text(c['text']), owner=c['owner'], made_on=made_on,
                              source=_text(c['source']), task_id=task))
        open_.sort(key=lambda c: (OWNERS.index(c['owner']), c['made_on'], str(c['id'])))

        bring_up, seen = [], set()
        for b in m.get('bring_up', ()):
            _work(b)
            if b['id'] in seen:
                raise ValueError('duplicate bring-up id')
            seen.add(b['id'])
            task = b.get('task_id')
            if not _text(b.get('text')) or (task is not None and task in tasks):
                continue  # already listed as an open commitment: one record per action
            bring_up.append(dict(id=b['id'], text=_text(b['text']), done=b.get('done') is True, task_id=task))

        topics, left_out = pick_topics(m.get('topics', ()), today=today)

        last = [dict(on=x['on'], text=_text(x['text'])) for x in m.get('last', ())
                if _text(x.get('text')) and _day(x['on']) <= today]
        last.sort(key=lambda x: x['on'], reverse=True)
        last = last[:MAX_LAST]

        goal = _text(m.get('goal')) or None
        parts = dict(goal=goal, open=open_, bring_up=bring_up, topics=topics, last=last)
        sections = [name for name in ORDER if parts[name]]
        if not sections:
            return None
        return dict(meeting=meeting_id, about=m.get('about'), sections=sections, left_out=left_out, **parts)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
