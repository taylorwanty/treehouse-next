"""Unmounted tool. The twice-a-day headline check behind Home's headline strip.

It decides; it does not fetch. The caller gives it one reader per outlet, and
the reader returns that outlet's front-page items however the routine already
gets them. This file opens no connection, keeps no state and needs no model,
so a check costs almost no agent time. Headlines are public news: nothing from
the work side or the personal side is read here.

Rules (Taylor, Dec 24; design review):
- Three outlets: Wall Street Journal, New York Times, The Economist.
- Twice a day, at 7 AM and 1 PM. Asked again between checks, it does nothing
  and calls no reader. It must not look like real-time monitoring: every
  result carries the time of the check and the time of the next one.
- A very high bar. A story qualifies only if it leads one outlet's front page,
  is fresh, is reported as news (not opinion or analysis), is worded as
  something that happened (not a forecast or a rumor), and a second outlet of
  the three is carrying it too. Usually the answer is no headline.
- One headline at a time. It runs out at the next check. A story already
  shown is not shown again.
- An outlet that could not be read is named, never passed over in silence.
"""
import hashlib
import re
from datetime import datetime, timedelta

OUTLETS = {  # key: (name shown, the only web addresses a link may point to)
    'wsj': ('Wall Street Journal', ('wsj.com',)),
    'nyt': ('New York Times', ('nytimes.com',)),
    'economist': ('The Economist', ('economist.com',)),
}
SLOTS = ('07:00', '13:00')
TOP = 5             # how far down a second outlet's page still counts as carrying it
MAX_AGE_HOURS = 12  # a lead story older than this is not a headline any more
MIN_SHARED = 3      # words two headlines must share to count as one story
KINDS = ('news', 'opinion', 'analysis', 'live')
SIDES = ('work', 'personal', 'both')

_SKIP = frozenset('''a an the and or but of to in on at for from by with as after before over under into amid
is are was were be been being it its this that these those his her their our your he she they we you i
says say said new will has have had not no more than up out about'''.split())
_UNSURE = re.compile(
    r"\b(may|might|could|would|should|likely|unlikely|expected|expects?|poised|set to|plans? to|planning|"
    r"considers?|considering|weighs?|weighing|mulls?|eyes|reportedly|rumou?rs?|rumou?red|sources? say|"
    r"said to|people familiar|talks|in talks|nears?|nearing|close to|hopes?|fears?|warns?|predicts?|"
    r"forecasts?|what to know|what it means|explained|how|why|opinion|analysis)\b|\?")


def _time(text):
    if not isinstance(text, str) or len(text) != 16:
        raise ValueError('time must be YYYY-MM-DDTHH:MM')
    moment = datetime.fromisoformat(text)
    if moment.isoformat(timespec='minutes') != text:
        raise ValueError('time must be YYYY-MM-DDTHH:MM')
    return moment


def _text(moment):
    return moment.isoformat(timespec='minutes')


def words(title):
    """The words that carry a headline's meaning: lower case, plural 's' dropped, small words left out."""
    if not isinstance(title, str):
        raise ValueError('a headline is text')
    found = re.findall(r"[a-z0-9]+", title.lower().replace('’', '').replace("'", ''))
    return frozenset(w[:-1] if len(w) > 3 and w.endswith('s') and not w.endswith('ss') else w
                     for w in found if w not in _SKIP and len(w) > 1)


def same_story(a, b):
    """True when two headlines share at least MIN_SHARED meaningful words and those are at least
    half of the shorter one. Differently worded reports of one event are missed on purpose:
    with a high bar, no headline is better than a wrong match."""
    one, two = words(a), words(b)
    shared = len(one & two)
    return shared >= MIN_SHARED and shared * 2 >= min(len(one), len(two))


def happened(title):
    """False for forecasts, rumors, questions and explainers."""
    return isinstance(title, str) and bool(title.strip()) and not _UNSURE.search(title.lower())


def slots(now):
    """The checks around now: (the latest one at or before now, the next one), as time text."""
    moment = _time(now)
    day = moment.replace(hour=0, minute=0)
    marks = [day + timedelta(days=d, hours=int(s[:2]), minutes=int(s[3:])) for d in (-1, 0, 1) for s in SLOTS]
    return _text(max(m for m in marks if m <= moment)), _text(min(m for m in marks if m > moment))


def due(now, last_run):
    """True when a check time has passed since the last run. last_run is time text or None."""
    latest, _ = slots(now)
    if last_run is not None and _time(last_run) > _time(now):
        raise ValueError('last run is in the future')
    return last_run is None or last_run < latest


def _items(outlet, read_feed, moment):
    """One outlet's usable items, or None when it could not be read."""
    try:
        raw = read_feed(outlet)
    except Exception:
        return None  # named as unavailable by the caller
    if raw is None:
        return None
    hosts, out = OUTLETS[outlet][1], []
    if not isinstance(raw, (list, tuple)):
        raise ValueError('a feed is a list of items')
    for item in raw:
        if not isinstance(item, dict) or any(f not in item for f in ('title', 'url', 'at', 'rank')):
            raise ValueError('a feed item is missing a field')
        if item.get('kind') not in KINDS:
            raise ValueError('unknown item kind')
        rank = item['rank']
        if isinstance(rank, bool) or not isinstance(rank, int) or rank < 1:
            raise ValueError('rank must be 1 or more')
        at = _time(item['at'])
        url = item['url']
        found = re.match(r'https://([a-z0-9.-]+)(/|$)', url) if isinstance(url, str) else None
        if not found or not any(found.group(1) == h or found.group(1).endswith('.' + h) for h in hosts):
            continue  # a link that is not the outlet's own is never passed on
        if item['kind'] != 'news' or rank > TOP or at > moment or not happened(item['title']):
            continue
        out.append(dict(outlet=outlet, title=item['title'].strip(), url=url, at=item['at'], rank=rank))
    return sorted(out, key=lambda i: (i['rank'], i['at'], i['url']))


def check(*, read_feed, now, last_run=None, shown=(), side='personal'):
    """read_feed(outlet key) -> [{'title', 'url', 'at', 'rank', 'kind'}], or None if it could not be read.
    'rank' is the place on the front page (1 leads); 'kind' is one of KINDS.
    shown: [{'id', 'title'}] headlines already put on Home, so none repeats.
    Times are 'YYYY-MM-DDTHH:MM' text in phone local time.

    Not due: {'ran': False, 'next_check'} and no reader is called.
    Otherwise {'ran': True, 'slot', 'checked_at', 'next_check', 'unavailable': [outlet keys],
               'headline': None or {'id', 'side', 'at', 'expires', 'read': False, 'confirmed': True,
                                    'title', 'outlet', 'url',
                                    'sources': [{'outlet', 'name', 'title', 'url', 'at'}]}}.
    The headline has the keys home_select.pick_headline reads. 'at' is when the
    leading outlet reported it, not when it was checked.
    """
    if side not in SIDES:
        raise ValueError('unknown side')
    moment = _time(now)
    if not isinstance(shown, (list, tuple)) or not all(isinstance(s, dict) and 'title' in s for s in shown):
        raise ValueError('shown is a list of headlines already on Home')
    slot, coming = slots(now)
    if not due(now, last_run):
        return dict(ran=False, next_check=coming)

    feeds, unavailable = {}, []
    for outlet in OUTLETS:
        items = _items(outlet, read_feed, moment)
        if items is None:
            unavailable.append(outlet)
        else:
            feeds[outlet] = items

    oldest = _text(moment - timedelta(hours=MAX_AGE_HOURS))
    found = []
    for place, outlet in enumerate(feeds):
        for lead in feeds[outlet]:
            if lead['rank'] != 1 or lead['at'] < oldest:
                continue
            if any(same_story(lead['title'], s['title']) for s in shown):
                continue
            backing = []
            for other in feeds:
                match = next((i for i in feeds[other] if other != outlet and same_story(lead['title'], i['title'])), None)
                if match:
                    backing.append(match)
            if backing:
                found.append((-len(backing), -_time(lead['at']).timestamp(), place, lead, backing))
    result = dict(ran=True, slot=slot, checked_at=now, next_check=coming, unavailable=unavailable, headline=None)
    if not found:
        return result
    _, _, _, lead, backing = min(found, key=lambda f: f[:3])
    key = hashlib.sha256(' '.join(sorted(words(lead['title']))).encode()).hexdigest()[:10]
    result['headline'] = dict(
        id='hl-%s-%s' % (lead['at'][:10], key), side=side, at=lead['at'], expires=coming, read=False, confirmed=True,
        title=lead['title'], outlet=OUTLETS[lead['outlet']][0], url=lead['url'],
        sources=[dict(outlet=s['outlet'], name=OUTLETS[s['outlet']][0], title=s['title'], url=s['url'], at=s['at'])
                 for s in [lead] + backing])
    return result

