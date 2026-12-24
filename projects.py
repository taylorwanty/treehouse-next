"""Unmounted helper. Project status, and chats grouped per project.

Call it once per side: with Punch's readers and side='work', or with Caesar's
readers and side='personal'. A project or chat from the other side is refused,
so nothing crosses. A project's chats go to that side's agent only.

Rules (Dec 24 design review, added 04:22 PT):
- Each project has its own page: status, next step, decisions so far and its
  own chats.
- A project chat is separate from the main chat with that agent, and is kept.
- "New chat in this project" starts a fresh chat that already knows the
  project's status, next step and decisions. Nothing is sent: the new chat is
  handed back for the caller to save.
- The list says how many are open and how many are waiting on Taylor.
"""
SIDES = ('work', 'personal')
AGENT = {'work': 'punch', 'personal': 'caesar'}
STATES = ('waiting_on_you', 'active', 'not_started', 'closed')  # also the list order


def _owner(authorize, side):
    if authorize() is not True:
        raise PermissionError('owner required')
    if side not in SIDES:
        raise ValueError('unknown side')


def _projects(read_projects, side):
    out = {}
    for p in read_projects(side):
        if p.get('side') != side:
            raise ValueError('project belongs to the other side')
        if p['id'] in out:
            raise ValueError('duplicate project id')
        if p['state'] not in STATES:
            raise ValueError('unknown project state')
        out[p['id']] = p
    return out


def _chats(read_chats, side, projects):
    """Returns ({project id: [chats]}, [main chats]), each newest first."""
    grouped, main, seen = {i: [] for i in projects}, [], set()
    for c in read_chats(side):
        if c.get('side') != side or c.get('agent') != AGENT[side]:
            raise ValueError('chat belongs to the other side')
        if c['id'] in seen:
            raise ValueError('duplicate chat id')
        seen.add(c['id'])
        home = c.get('project')
        if home is None:
            main.append(c)
        elif home in grouped:
            grouped[home].append(c)
        else:
            raise ValueError('chat names a project that is not on this side')
    newest = lambda rows: sorted(sorted(rows, key=lambda c: c['id']), key=lambda c: c['updated'], reverse=True)
    return {i: newest(rows) for i, rows in grouped.items()}, newest(main)


def _row(chat):
    return dict(id=chat['id'], title=chat.get('title') or 'New chat', updated=chat['updated'])


def list_projects(*, authorize, read_projects, read_chats, side, include_closed=False):
    """read_projects(side) -> [{'id', 'side', 'name', 'state', 'status', 'next_step', 'updated',
                                'who', 'decisions': [text]}]
    read_chats(side) -> [{'id', 'side', 'agent', 'project': id or None, 'title', 'updated'}]
    'state' is one of STATES; 'status' is the agent's one line ("Starts Jan 7").
    'updated' is sortable text such as '2026-01-05T11:30'.

    Returns {'projects': [{'id', 'name', 'state', 'status', 'waiting_on_you': bool, 'updated', 'chats': count}],
             'open': count, 'waiting_on_you': count, 'main_chats': [{'id', 'title', 'updated'}]}.
    Waiting on Taylor comes first, then active, then not started; newest first in each.
    """
    _owner(authorize, side)
    projects = _projects(read_projects, side)
    grouped, main = _chats(read_chats, side, projects)
    rows = sorted(projects.values(), key=lambda p: p['id'])
    rows.sort(key=lambda p: p['updated'], reverse=True)
    rows.sort(key=lambda p: STATES.index(p['state']))
    live = [p for p in rows if p['state'] != 'closed']
    return dict(
        projects=[dict(id=p['id'], name=p['name'], state=p['state'], status=p['status'],
                       waiting_on_you=p['state'] == 'waiting_on_you', updated=p['updated'],
                       chats=len(grouped[p['id']]))
                  for p in (rows if include_closed else live)],
        open=len(live), waiting_on_you=sum(p['state'] == 'waiting_on_you' for p in live),
        main_chats=[_row(c) for c in main])


def project_page(*, authorize, read_projects, read_chats, side, project_id):
    """Returns {'id', 'side', 'agent', 'name', 'state', 'status', 'next_step', 'waiting_on_you', 'updated',
                'who', 'decisions': [text, in the order given], 'chats': [{'id', 'title', 'updated'}]}.
    Only this project's chats are listed, newest first. A closed project keeps its page and chats."""
    _owner(authorize, side)
    projects = _projects(read_projects, side)
    if project_id not in projects:
        raise LookupError('no such project on this side')
    grouped, _ = _chats(read_chats, side, projects)
    p = projects[project_id]
    return dict(id=p['id'], side=side, agent=AGENT[side], name=p['name'], state=p['state'], status=p['status'],
                next_step=p.get('next_step'), waiting_on_you=p['state'] == 'waiting_on_you', updated=p['updated'],
                who=p.get('who'), decisions=list(p.get('decisions') or ()),
                chats=[_row(c) for c in grouped[project_id]])


def new_chat(*, authorize, read_projects, side, project_id, now, title=None):
    """A fresh chat in a project, for the caller to save. It is not sent anywhere.
    Returns {'project', 'side', 'agent', 'title', 'updated', 'messages': [],
             'knows': {'name', 'status', 'next_step', 'decisions'}}.
    'knows' is what the agent is given at the start, so Taylor does not repeat it."""
    _owner(authorize, side)
    projects = _projects(read_projects, side)
    if project_id not in projects:
        raise LookupError('no such project on this side')
    p = projects[project_id]
    if p['state'] == 'closed':
        raise ValueError('project is closed')
    if title is not None and (not isinstance(title, str) or not title.strip()):
        raise ValueError('title must be text')
    return dict(project=project_id, side=side, agent=AGENT[side], title=title.strip() if title else None,
                updated=now, messages=[],
                knows=dict(name=p['name'], status=p['status'], next_step=p.get('next_step'),
                           decisions=list(p.get('decisions') or ())))


def pick_up(*, authorize, read_projects, read_chats, side, project_id, now):
    """"Pick up where I left off" on a project. It opens the project's newest chat. With no chat
    yet it hands back a fresh one (see new_chat) for the caller to save. Nothing is sent either way.
    Returns {'action': 'open', 'project', 'side', 'agent', 'chat': {'id', 'title', 'updated'}},
         or {'action': 'new', 'project', 'side', 'agent', 'chat': the new_chat() record},
         or {'action': 'none', 'project', 'side', 'agent', 'chat': None} for a closed project with no chats."""
    page = project_page(authorize=authorize, read_projects=read_projects, read_chats=read_chats, side=side,
                        project_id=project_id)
    out = dict(project=project_id, side=side, agent=AGENT[side])
    if page['chats']:
        return dict(out, action='open', chat=page['chats'][0])
    if page['state'] == 'closed':
        return dict(out, action='none', chat=None)
    return dict(out, action='new', chat=new_chat(authorize=authorize, read_projects=read_projects, side=side,
                                                  project_id=project_id, now=now))
