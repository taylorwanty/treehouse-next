"""Unmounted display helper. Decides who a quick add or an All-scope chat message goes to.

It runs where Taylor types, before either agent is involved. It takes no reader
and calls no agent: the decision comes from fixed word lists, the scope switch,
the kind of quick add, and Taylor's own pick. Work content is never handed to
Caesar to be classified, and personal content is never handed to Punch.

Rules (Dec 24 prototype and build plan, "one capture path"):
- He always sees where an item goes before it is saved or sent, and can switch.
- Saying the agent's name first decides it. Otherwise words about work go to
  Punch and personal words go to Caesar.
- Words from both sides, or from neither side in All scope, need a pick. An
  item that needs a pick is given to nobody.
- One message with a work half and a personal half is split in two, and each
  agent gets only its own half.
- Taylor, Dec 25: work-looking text headed to Caesar is blocked and he is
  asked to pick, however it was headed there (Caesar named first, Caesar's
  chat, a meal or workout). It reaches Caesar only after his own pick on that
  part; Caesar is never the one to decide what it is.
- Nothing here sends or saves. for_agent() returns the texts one agent may be
  given; the caller does the giving after Taylor confirms.
"""
import re

AGENTS = ('punch', 'caesar')
SCOPES = ('all', 'work', 'personal')
SIDE = {'punch': 'work', 'caesar': 'personal'}
_SCOPE_AGENT = {'work': 'punch', 'personal': 'caesar', 'all': None}
# The "+" sheet: six choices, in this order (Taylor, Dec 24). None: either agent. Otherwise
# the kind itself decides. A reminder is a task; a company or person is found through search.
KINDS = {'task': None, 'note': None, 'post_meeting': 'punch', 'meal': 'caesar', 'workout': 'caesar', 'ask': None}
LABELS = {'task': 'Task or reminder', 'note': 'Note', 'post_meeting': 'Post-meeting', 'meal': 'Meal',
          'workout': 'Workout', 'ask': 'Ask'}
WHY = ('named', 'kind', 'picked', 'work_words', 'personal_words', 'scope')
CHECKS = ('looks_like_work', 'looks_personal')

_WORK = re.compile(r'\b(company|companies|clients?|investors?|funds?|deals?|loans?|startups?|founders?|intro|vc|series|seed|'
                   r'meeting|prep|vault|pipeline|portfolio|briefing|diligence|term sheet)\b', re.I)
_PERSONAL = re.compile(r'\b(eat|ate|log|meal|eggs|toast|lunch|dinner|breakfast|workout|yoga|f45|habits?|spanish|grocer\w*|sleep|'
                       r'stocks?|economist|fundstrat|wife|dad|vet|birthday|mom|family|nephew|gift|flight home)\b', re.I)
_NAME = re.compile(r'^\s*(punch|caesar|cesar)\b', re.I)
_AND = re.compile(r'\s+and\s+', re.I)


def _plain(text):
    return ' ' + re.sub(r'[^a-z0-9]+', ' ', str(text).lower()).strip() + ' '


def _names(text, names):
    if not isinstance(names, (list, tuple, set, frozenset)):
        raise ValueError('names must be a list')
    flat = _plain(text)
    return any(len(_plain(n).strip()) >= 3 and _plain(n) in flat for n in names)


def where(text, *, work_names=(), personal_names=()):
    """Where the words alone point. Returns {'agent', 'why', 'looks'}.
    looks: 'work', 'personal', 'both' or None, from the words only, whatever name was said.
    work_names / personal_names: names already on the phone for that side (companies; family).
    They are matched here and passed to nobody.
    """
    if not isinstance(text, str):
        raise ValueError('text must be text')
    work = bool(_WORK.search(text)) or _names(text, work_names)
    personal = bool(_PERSONAL.search(text)) or _names(text, personal_names)
    looks = 'both' if work and personal else 'work' if work else 'personal' if personal else None
    named = _NAME.match(text)
    if named:
        return dict(agent='punch' if named.group(1).lower() == 'punch' else 'caesar', why='named', looks=looks)
    if looks == 'work':
        return dict(agent='punch', why='work_words', looks=looks)
    if looks == 'personal':
        return dict(agent='caesar', why='personal_words', looks=looks)
    return dict(agent=None, why=None, looks=looks)


def _check(agent, why, looks):
    # A note for the screen: the words disagree with where it is going. For Punch it is only a note.
    # For Caesar the part is held first (_part); this note stays on it after Taylor's own pick.
    if agent == 'caesar' and looks in ('work', 'both'):
        return 'looks_like_work'
    if why == 'kind' or agent is None:
        return None
    if agent == 'punch' and looks in ('personal', 'both'):
        return 'looks_personal'
    return None


def _held(agent, looks):
    """Work-looking text headed to Caesar (Taylor, Dec 25). Words from both sides look like work too."""
    return agent == 'caesar' and looks in ('work', 'both')


def _part(text, agent, why, looks):
    if _held(agent, looks):
        # Blocked: given to nobody until Taylor picks. The check says why the screen is asking.
        return dict(text=text, agent=None, why=None, looks=looks, check='looks_like_work')
    return dict(text=text, agent=agent, why=why, looks=looks, check=_check(agent, why, looks))


def route(*, authorize, text, scope, kind='ask', chosen=None, work_names=(), personal_names=()):
    """Returns {'parts': [{'text', 'agent': 'punch'|'caesar'|None, 'why', 'looks', 'check'}], 'needs_pick': int}.

    scope: the All / Work / Personal switch. kind: a key of KINDS (the "+" sheet); chat uses 'ask'.
    chosen: the agent Taylor tapped, or whose chat he is already in. It always wins.
    Order: chosen, then a kind that belongs to one agent, then a name said first,
    then the words, then the scope. agent None means "Work or personal? Pick one."
    A part headed to Caesar that looks like work comes back with agent None and check
    'looks_like_work', whatever headed it there: only pick() can give it to Caesar.
    """
    if authorize() is not True:
        raise PermissionError('owner required')
    if scope not in SCOPES:
        raise ValueError('unknown scope')
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError('unknown kind')
    if chosen is not None and chosen not in AGENTS:
        raise ValueError('unknown agent')
    if not isinstance(text, str) or not text.strip():
        raise ValueError('text required')
    text = text.strip()
    fixed = KINDS[kind]
    if fixed and _SCOPE_AGENT[scope] not in (None, fixed):
        raise ValueError('kind not offered in this scope')
    if fixed and chosen not in (None, fixed):
        raise ValueError('kind belongs to the other agent')
    looks = lambda t: where(t, work_names=work_names, personal_names=personal_names)
    if fixed:
        parts = [_part(text, fixed, 'kind', looks(text)['looks'])]
    elif chosen:
        parts = [_part(text, chosen, 'picked', looks(text)['looks'])]
    else:
        halves = [dict(looks(h), text=h.strip()) for h in _AND.split(text)]
        if len(halves) == 2 and all(h['agent'] and h['looks'] != 'both' for h in halves) and halves[0]['agent'] != halves[1]['agent']:
            parts = [_part(h['text'], h['agent'], h['why'], h['looks']) for h in halves]
        else:
            w = looks(text)
            if w['agent'] is None and w['looks'] is None and _SCOPE_AGENT[scope]:
                w = dict(agent=_SCOPE_AGENT[scope], why='scope', looks=None)
            parts = [_part(text, w['agent'], w['why'], w['looks'])]
    return dict(parts=parts, needs_pick=sum(p['agent'] is None for p in parts))


def pick(part, agent):
    """Taylor taps Punch or Caesar on one part. Returns the new part; the old one is not changed."""
    if agent not in AGENTS:
        raise ValueError('unknown agent')
    if not isinstance(part, dict) or not isinstance(part.get('text'), str):
        raise ValueError('not a routed part')
    if part.get('why') == 'kind' and part.get('agent') != agent:
        raise ValueError('kind belongs to the other agent')
    looks = part.get('looks')
    if looks not in (None, 'work', 'personal', 'both'):
        raise ValueError('not a routed part')
    # His own pick stands, for Caesar too: this is the one way work-looking text reaches Caesar.
    return dict(text=part['text'], agent=agent, why='picked', looks=looks, check=_check(agent, 'picked', looks))


def for_agent(parts, agent):
    """The texts this agent may be given, in order. Call it once per agent with that
    agent's own sender. A part still waiting for a pick is in neither list."""
    if agent not in AGENTS:
        raise ValueError('unknown agent')
    out = []
    if not isinstance(parts, (list, tuple)):
        raise ValueError('parts must be a list')
    for p in parts:
        if not isinstance(p, dict) or 'agent' not in p or not isinstance(p.get('text'), str):
            raise ValueError('not a routed part')
        if p['agent'] is None:
            continue
        if p['agent'] not in AGENTS or p.get('why') not in WHY:
            raise ValueError('part was not routed here')
        if _held(p['agent'], p.get('looks')) and p['why'] != 'picked':
            raise ValueError('work-looking text reaches Caesar only by Taylor\'s pick')
        if p['agent'] == agent:
            out.append(p['text'])
    return out
