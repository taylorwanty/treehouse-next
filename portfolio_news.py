"""Unmounted Punch reader. Portfolio news from the alerts Punch already receives.

Work side only: never call this from a Caesar route. It reads nothing itself;
alerts and the portfolio list come from Punch's readers. It never sends
anything. A big story at a colleague's company only says a heads-up draft may
be offered; Taylor writes and sends it himself.

Rules (Taylor, Dec 24):
- His companies show all news. Colleagues' companies show big changes only;
  routine stories are counted and sit behind one tap.
- A big change is: layoffs, a leadership exit, funding, an acquisition, a
  lawsuit or a shutdown.
- The same story from several outlets is shown once, with every source kept.
"""
import re
from datetime import datetime

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

MAX_TITLE = 300  # the part of a headline the rules read; they slow down badly on very long text
BIG = ('shutdown', 'acquisition', 'layoffs', 'leadership_exit', 'lawsuit', 'funding')  # checked in this order
LABELS = dict(zip(BIG, ('Shutdown', 'Acquisition', 'Layoffs', 'Leadership exit', 'Lawsuit', 'Funding')))

_LEADER = r'(ceo|cfo|coo|cto|cmo|chief \w+( \w+)? officer|chief executive|finance chief|co-?founder|founder|president|chair(man|woman)?)'
_EXIT = r'(steps? down|stepping down|resign(s|ed|ing)?|leav(es|ing)|to leave|departs?|departing|departure|exits?|ousted|fired)'
_RULES = dict(
    shutdown=r'\b(shuts? down|shutting down|shutdown|shutters?|closes its doors|closing its doors|ceases? operations'
             r'|winds? down|winding down|bankruptcy|bankrupt|chapter (7|11)|insolven(t|cy))\b',
    acquisition=r'\b(acquires?|acquired|acquiring|acquisition|to buy|buys|bought by|merger|merges?|merging|takeover)\b',
    layoffs=r'\b(layoffs?|lays? off|laid off|laying off|job cuts|cuts? (\d[\d,]*|\w+) jobs|workforce reduction'
            r'|cuts? (\d+%|\w+ percent|half|(a|one|two|three)[ -](half|third|quarter|fifth|sixth|tenth)s?) of (its |the )?'
            r'(staff|workforce|team|employees)|downsiz(es|ing))\b',
    leadership_exit=r'\b%s\b.*\b%s\b|\b%s\b.*\b%s\b' % (_LEADER, _EXIT, _EXIT, _LEADER),
    lawsuit=r'\b(lawsuit|sues|sued|suing|class action|files suit|indicted|indictment)\b',
    funding=r'\b(rais(es?|ed|ing) \$|funding round|series [a-k]|seed round|secures? \$|lands? \$|closes \$'
            r'|venture debt|new funding|in funding)\b',
)


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def classify(title):
    """Returns the kind of big change a headline describes, or None for routine news."""
    try:
        if not isinstance(title, str):
            return None
        low = title[:MAX_TITLE].lower().replace('’', "'")
        for kind in BIG:
            if re.search(_RULES[kind], low):
                return kind
        return None
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def _plain(title, source):
    """Headline with the outlet's name cut from the end, lower case, letters and digits only."""
    t = title.strip()
    for sep in (' - ', ' | ', ' – ', ' — '):
        head, found, tail = t.rpartition(sep)
        if found and tail.strip().lower() == str(source).strip().lower():
            t = head
    return re.sub(r'[^a-z0-9]+', ' ', t.lower()).strip()


def _readable(alert):
    """Whether an alert can be shown: it has a headline and a time. A time written any way but
    'YYYY-MM-DDTHH:MM' is refused outright, because times are compared as text."""
    try:
        if not isinstance(alert.get('title'), str) or not alert['title'].strip() or alert.get('at') is None:
            return False
        at = alert['at']
        try:
            if isinstance(at, str) and len(at) == 16 and datetime.fromisoformat(at).isoformat(timespec='minutes') == at:
                return True
        except ValueError:
            pass
        raise ValueError('time must be YYYY-MM-DDTHH:MM')
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def merge(alerts):
    """alerts: [{'id', 'company_id', 'title', 'source', 'url', 'at'}], 'at' as 'YYYY-MM-DDTHH:MM'.
    Two alerts are one story when they are about the same company and have the same
    link, the same headline, or the same kind of big change on the same day.
    Returns stories, newest first; each leads with its earliest alert. An alert with no headline
    or no time is left out.
    """
    try:
        stories, by_key = [], {}
        _work(*alerts)
        alerts = [a for a in alerts if _readable(a)]
        for a in sorted(alerts, key=lambda a: (a['at'], str(a['id']))):
            co, big = a['company_id'], classify(a['title'])
            keys = [(co, 'title', _plain(a['title'], a['source']))]
            if a.get('url'):
                keys.append((co, 'url', a['url']))
            if big:
                keys.append((co, big, a['at'][:10]))
            story = next((by_key[k] for k in keys if k in by_key), None)
            if story is None:
                story = dict(id=a['id'], company_id=co, title=a['title'], big=big, at=a['at'], sources=[])
                stories.append(story)
            elif story['big'] is None and big:
                story['big'] = big
                keys.append((co, big, story['at'][:10]))
            if not any(s['source'] == a['source'] for s in story['sources']):
                story['sources'].append(dict(source=a['source'], url=a.get('url'), at=a['at']))
            for k in keys:
                by_key.setdefault(k, story)
        stories.sort(key=lambda s: s['at'], reverse=True)
        return stories
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def _firm_key(name):  # the same key tools/firm_list_import.py and colleagues.py make
    if not isinstance(name, str) or not name.strip():
        raise ValueError('a name is needed')
    key = re.sub(r'[\W_]+', '-', name.casefold()).strip('-')  # letters and digits of any alphabet
    if not key:
        raise ValueError('a name is needed')
    return key


def portfolio_news(*, authorize, read_alerts, read_portfolio, show_routine=False):
    """read_portfolio() -> [{'id', 'name', 'manager': colleague's name, or None when it is Taylor's}]
    A row with no 'id' (the firm list's own rows, one line per investor) gets the firm-list key made
    from its name, and an alert's 'company_id' is then matched against that key.
    read_alerts() -> [{'id', 'company_id', 'title', 'source', 'url', 'at'}]

    Returns {'yours': [story], 'colleagues_big': [story], 'colleagues_routine': [story] (empty unless
             show_routine), 'routine_count': int, 'not_in_portfolio': int,
             'unreadable': alerts left out for having no headline or no time,
             'summary': {'yours': int, 'big_at_colleagues': int, 'managers': [names]}}
    story: {'id', 'company_id', 'company', 'manager', 'title', 'big': kind or None, 'label', 'at',
            'sources': [{'source', 'url', 'at'}], 'heads_up': {'to', 'needs_taylor': True} or None}
    """
    try:
        if authorize() is not True:
            raise PermissionError('owner required')
        portfolio = {}
        for c in read_portfolio():
            _work(c)
            manager = c.get('manager')
            if manager is not None and (not isinstance(manager, str) or not manager.strip()):
                raise ValueError('manager must be a name or None')
            if 'id' not in c:
                # A row straight from the firm list: no id, and one line per investor.
                key = _firm_key(c['name'])
                if key in portfolio:
                    was = portfolio[key].get('manager')
                    # One manager written two ways ('Dana Whitfield', 'dana  whitfield') is one manager.
                    if (was is None) != (manager is None) or (manager is not None and _firm_key(was) != _firm_key(manager)):
                        raise ValueError('two relationship managers for one company')
                    continue
                c = dict(c, id=key)
            elif c['id'] in portfolio:
                raise ValueError('duplicate company')
            portfolio[c['id']] = c
        alerts = list(read_alerts())
        _work(*alerts)
        unreadable = sum(1 for a in alerts if not _readable(a))
        known = [a for a in alerts if a['company_id'] in portfolio]

        yours, big, routine = [], [], []
        for s in merge(known):
            co = portfolio[s['company_id']]
            manager = co.get('manager')
            s.update(company=co['name'], manager=manager, label=LABELS.get(s['big']), heads_up=None)
            if manager is None:
                yours.append(s)
            elif s['big']:
                s['heads_up'] = dict(to=manager, needs_taylor=True)  # a draft he may write; nothing is sent
                big.append(s)
            else:
                routine.append(s)
        named = {}
        for s in big:
            named.setdefault(_firm_key(s['manager']), s['manager'])  # one manager written two ways is named once
        managers = sorted(named.values())
        return dict(yours=yours, colleagues_big=big, colleagues_routine=routine if show_routine is True else [],
                    routine_count=len(routine), not_in_portfolio=len(alerts) - len(known), unreadable=unreadable,
                    summary=dict(yours=len(yours), big_at_colleagues=len(big), managers=managers))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
