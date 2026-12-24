"""Unmounted display helper. The News list: filters, saved stories, read and new.

It serves both sides, one reader call per side: work stories come from Punch's
reader and personal stories from Caesar's. In 'work' scope the personal reader
is never called and no personal story is returned, and the reverse. A story
marked for the side that was not asked is refused, so nothing crosses.

It only lists and marks. It fetches no story, opens no link and saves nothing:
opening a story or tapping Save returns the one change for the caller to keep.

Already in the Dec 18 app, and not rebuilt here: a private Saved queue
(`release/saved_items.py`: save, remove, and a read mark on a saved item) with
its owner routes. A "saved" or "not_saved" change from here is that queue's
save or remove. New here: the filters, New or Read on every story (not only
saved ones), and the headline rule.

Rules (Dec 24 prototype, "News"):
- Filters are "All", then "Portfolio" when there is portfolio news, then the
  other kinds that have a story, then "Saved". A filter with no story is not
  offered; asking for one that is not offered gives "All".
- Every row says New or Read, and Saved when it is.
- A headline sits on Home until he reads it or its time there ends. Only then
  is it in News. It is never in both places.
- His own companies show all their news. A colleague's company shows big
  changes only; routine stories there are counted, not listed
  (`portfolio_news.py` holds that rule and the Portfolio page's sections).
- Saved lists the saved stories of the list above, as the prototype does. A
  routine story at a colleague's company is not in that list, so it is not
  under Saved either (see "Later ideas" in BUILD_QUEUE.md).
- Newest first.
"""
from datetime import datetime

SCOPES = ('all', 'work', 'personal')
SIDES = ('work', 'personal')
ALL, SAVED, PORTFOLIO = 'All', 'Saved', 'Portfolio'
NOTHING_SAVED = 'Nothing saved yet. Open a story and tap Save.'
NOTHING = 'No stories right now.'
MAX_KIND = 40


def _time(text, name):
    """Times are compared as text here, so each must be written the one way: 'YYYY-MM-DDTHH:MM'."""
    try:
        ok = isinstance(text, str) and len(text) == 16 and datetime.fromisoformat(text).isoformat(timespec='minutes') == text
    except ValueError:
        ok = False
    if not ok:
        raise ValueError(name + ' must be YYYY-MM-DDTHH:MM')
    return text


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _owner(authorize, scope):
    if authorize() is not True:
        raise PermissionError('owner required')
    if scope not in SCOPES:
        raise ValueError('unknown scope')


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


def _flag(story, name):
    value = story.get(name, False)
    if value is not True and value is not False:
        raise ValueError(name + ' must be True or False')
    return value


def _stories(read_stories, scope, now):
    """Every story this scope may see, newest first, each checked. One reader call per side."""
    _time(now, 'now')
    found = {}
    for side in (SIDES if scope == 'all' else (scope,)):
        seen = set()
        for s in _rows(read_stories(side), 'stories'):
            if _need(s, 'id', 'at').get('side') not in (side, 'both'):
                raise ValueError('a story from the %s reader must be marked %s' % (side, side))
            if s['id'] in seen:
                raise ValueError('duplicate story')
            seen.add(s['id'])
            kind, title = _text(s.get('kind')), _text(s.get('title'))
            if not kind or len(kind) > MAX_KIND or kind in (ALL, SAVED):
                raise ValueError('a story needs a kind, and "All" and "Saved" are taken')
            if not title:
                raise ValueError('a story needs a title')
            headline = s.get('headline') is True
            manager = s.get('manager')
            if manager is not None and not _text(manager):
                raise ValueError('manager must be a name or None')
            if kind == PORTFOLIO and s['side'] != 'work':
                raise ValueError('portfolio news is work news')
            story = dict(
                id=s['id'], side=s['side'], kind=kind, title=title, at=_time(s['at'], 'at'),
                read=_flag(s, 'read'), saved=_flag(s, 'saved'),
                headline=headline, expires=_time(s.get('expires'), 'expires') if headline else None,
                whose=None if kind != PORTFOLIO else ('yours' if manager is None else _text(manager)),
                big=bool(s.get('big')), keep_with=[side])
            if story['at'] > now:
                raise ValueError('a story cannot be from after now')
            if s['id'] in found:
                other = found[s['id']]
                if story['side'] != 'both' or other['side'] != 'both':
                    raise ValueError('the same story id on both sides')
                other['read'] = other['read'] or story['read']
                other['saved'] = other['saved'] or story['saved']
                other['keep_with'].append(side)
                continue
            found[s['id']] = story
    return sorted(found.values(), key=lambda s: (s['at'], str(s['id'])), reverse=True)


def on_home(story, now):
    """True while a headline is still Home's to show: unread and its time there not ended."""
    _need(story, 'headline', 'read', 'expires')
    if story['headline'] is not True:
        return False
    return story['read'] is not True and _time(now, 'now') < _time(story['expires'], 'expires')


def _routine(story):
    return story['kind'] == PORTFOLIO and story['whose'] != 'yours' and not story['big']


def _row(s):
    return dict(id=s['id'], side=s['side'], kind=s['kind'], title=s['title'], at=s['at'], whose=s['whose'],
                headline=s['headline'], read=s['read'], saved=s['saved'], state='Read' if s['read'] else 'New')


def news_list(*, authorize, read_stories, scope, now, show='All'):
    """read_stories(side) -> [{'id', 'side', 'kind': the label shown ('Funding', 'Portfolio', ...),
                               'title', 'at', 'read': bool, 'saved': bool,
                               'headline': True and 'expires' for a headline from the headline check,
                               'manager': name or None and 'big': kind or None for portfolio news}]
    side is 'work' or 'personal'; it is called once for each side the scope shows.
    A headline may be marked 'both'. Times are 'YYYY-MM-DDTHH:MM' text, phone local time.
    show: the filter he tapped.

    Returns {'scope', 'show': the filter applied, 'filters': [labels in order],
             'rows': [{'id', 'side', 'kind', 'title', 'at', 'whose': 'yours', a manager's name or None,
                       'headline': bool, 'read': bool, 'saved': bool, 'state': 'New' or 'Read'}],
             'empty': text to show when there are no rows, else None,
             'new': how many listed stories are unread, 'saved': how many are saved,
             'routine_hidden': colleagues' routine stories left out of the list,
             'on_home': headlines still on Home and so not listed,
             'grouped': True when the Portfolio page's sections apply (portfolio_news.py),
             'past_briefings': True when the link to past Briefings belongs under the list}.
    """
    _owner(authorize, scope)
    stories = _stories(read_stories, scope, now)
    waiting = [s for s in stories if on_home(s, now)]
    here = [s for s in stories if not on_home(s, now)]
    listed = [s for s in here if not _routine(s)]
    saved = [s for s in listed if s['saved']]

    kinds = []
    for s in listed:
        if s['kind'] not in kinds:
            kinds.append(s['kind'])
    if PORTFOLIO in kinds:
        kinds.remove(PORTFOLIO)
        kinds.insert(0, PORTFOLIO)
    filters = [ALL] + kinds + [SAVED]
    if show not in filters:
        show = ALL
    chosen = listed if show == ALL else saved if show == SAVED else [s for s in listed if s['kind'] == show]
    empty = None if chosen else NOTHING_SAVED if show == SAVED else NOTHING
    return dict(scope=scope, show=show, filters=filters, rows=[_row(s) for s in chosen], empty=empty,
                new=sum(1 for s in listed if not s['read']), saved=len(saved),
                routine_hidden=sum(1 for s in here if _routine(s)), on_home=len(waiting),
                grouped=show == PORTFOLIO, past_briefings=show == ALL and scope in ('all', 'work'))


def _find(read_stories, scope, now, story_id):
    for s in _stories(read_stories, scope, now):
        if s['id'] == story_id:
            return s
    raise ValueError('unknown story')


def open_story(*, authorize, read_stories, scope, story_id, now):
    """He opens a story, from News or from Home's headline strip. Returns
    {'story': the row as it is once read,
     'change': {'mark': 'read', 'id', 'at': now, 'keep_with': ['work'] or ['personal']} or None
               when it was read before,
     'leaves_home': True when this was a headline still on Home, which is in News from now on}.
    The caller keeps the change with the side named; nothing is fetched or sent."""
    _owner(authorize, scope)
    s = _find(read_stories, scope, now, story_id)
    first = not s['read']
    leaves = on_home(s, now)
    change = dict(mark='read', id=s['id'], at=now, keep_with=list(s['keep_with'])) if first else None
    s['read'] = True
    return dict(story=_row(s), change=change, leaves_home=leaves)


def toggle_saved(*, authorize, read_stories, scope, story_id, now):
    """He taps Save on an open story; a second tap removes it. Returns
    {'story': the row after the tap,
     'change': {'mark': 'saved' or 'not_saved', 'id', 'at': now, 'keep_with': [side]},
     'toast': 'Saved' or 'Removed from saved'}.
    A headline still on Home has not been opened, so it cannot be saved yet."""
    _owner(authorize, scope)
    s = _find(read_stories, scope, now, story_id)
    if on_home(s, now):
        raise ValueError('open the story first')
    adding = not s['saved']
    s['saved'] = adding
    return dict(story=_row(s),
                change=dict(mark='saved' if adding else 'not_saved', id=s['id'], at=now,
                            keep_with=list(s['keep_with'])),
                toast='Saved' if adding else 'Removed from saved')
