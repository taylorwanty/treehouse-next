"""Unmounted helper. The chat box "+": a photo, a file, or a call recording or notes.

It decides only. Nothing is uploaded, read or sent here: it is given a kind, a
file name and a size, and says what the app may do next. The file's contents
never reach this piece, and the file name is used for its ending only.

Rules (Taylor's notes on the prototype, Dec 24, and the design review):
- The destination is chosen before anything is attached. In Work it is Punch,
  in Personal it is Caesar. In All he picks first, and until he does nothing
  is planned and no session is looked up.
- It only goes to that agent. A session from the other side is refused.
- A call recording or meeting notes is a work choice. It offers the existing
  post-meeting recap (Punch's own workflow), not a second summarizer. He can
  run the recap or just attach it; nothing is chosen for him.
- The recap does not go through chat, so an unsent chat draft is not touched.
"""
SCOPES = ('all', 'work', 'personal')
SIDE = {'punch': 'work', 'caesar': 'personal'}
SCOPE_AGENT = {'work': 'punch', 'personal': 'caesar'}
NAMES = {'punch': 'Punch', 'caesar': 'Caesar'}
KINDS = ('photo', 'file', 'call')
CHOICES = ('recap', 'attach')

PHOTOS = ('jpg', 'jpeg', 'png', 'webp', 'heic', 'gif')
MEDIA = ('m4a', 'mp4', 'mov', 'mp3', 'wav', 'ogg', 'webm', 'flac')  # as release/meeting_capture.py DEMUX, Dec 18
NOTES = ('txt', 'md', 'vtt', 'srt', 'docx')                         # as its DOCS, without the typed 'notes'
FILES = ('pdf', 'docx', 'xlsx', 'pptx', 'csv', 'txt', 'md') + MEDIA

RECAP_MEDIA_MAX = 512 * 1024**2  # as release/meeting_capture.py MEDIA_MAX
RECAP_NOTES_MAX = 2 * 1024**2    # as its DOC_MAX
CHAT_MAX = 25 * 1024**2          # guessed

PICK = 'Is this work or personal? It only goes to that agent.'
OPTIONS = (('photo', 'Photo or screenshot', 'From your camera or gallery'),
           ('file', 'File', 'A document, spreadsheet or PDF'),
           ('call', 'Call recording or meeting notes', 'Punch can turn it into a recap'))
OFFER_TITLE = 'This looks like a call'
OFFER = ('Punch can run the same recap you get from Post-meeting download: summary, '
         'what each side promised, and proposed tasks for you to approve.')
LABELS = {'recap': 'Run the recap', 'attach': 'Just attach it'}


def _destination(authorize, scope, agent):
    """Returns the agent it goes to, or None when he still has to pick."""
    if authorize() is not True:
        raise PermissionError('owner required')
    if scope not in SCOPES:
        raise ValueError('unknown scope')
    if agent is not None and (not isinstance(agent, str) or agent not in SIDE):
        raise ValueError('unknown agent')
    if scope == 'all':
        return agent
    if agent not in (None, SCOPE_AGENT[scope]):
        raise ValueError('that agent is on the other side')
    return SCOPE_AGENT[scope]


def _pick():
    return dict(step='pick_destination', upload=False, prompt=PICK,
                picks=[dict(agent='punch', side='work', label='Work, to Punch'),
                       dict(agent='caesar', side='personal', label='Personal, to Caesar')])


def attach_options(*, authorize, scope, agent=None):
    """What the "+" sheet shows. scope is the All, Work or Personal switch; agent is his pick in All.

    Returns {'step': 'pick_destination', 'upload': False, 'prompt', 'picks': [{'agent', 'side', 'label'}]}
    or {'step': 'choose', 'upload': False, 'agent', 'side', 'note',
        'options': [{'kind', 'label', 'detail'}]}.
    The call recording choice is offered for Punch only.
    """
    to = _destination(authorize, scope, agent)
    if to is None:
        return _pick()
    return dict(step='choose', upload=False, agent=to, side=SIDE[to], note='Goes to %s only.' % NAMES[to],
                options=[dict(kind=k, label=label, detail=detail) for k, label, detail in OPTIONS
                         if k != 'call' or to == 'punch'])


def _ending(name):
    if not isinstance(name, str) or '.' not in name.strip('.'):
        raise ValueError('file name needs an ending')
    return name.rsplit('.', 1)[1].lower()


def plan_attachment(*, authorize, read_session, scope, kind, name, size, agent=None, choice=None):
    """What happens to one photo, file or recording, decided before any upload.

    read_session(agent) -> {'id', 'agent', 'side'}: the open chat with that agent. It is called only
    for a plain attachment, only after the destination is known, and only for that agent.
    size is in bytes. choice is None, 'recap' or 'attach', and is his answer to the recap offer.

    Returns one of:
    {'step': 'pick_destination', 'upload': False, 'prompt', 'picks'}        nothing else is worked out
    {'step': 'offer_recap', 'upload': False, 'agent', 'side', 'kind', 'ending', 'title', 'text',
     'choices': [{'choice', 'label'}]}                                      he has not answered yet
    {'step': 'recap', 'upload': True, 'agent': 'punch', 'side': 'work', 'kind', 'ending',
     'goes_to': 'post_meeting', 'source': 'recording' or 'notes'}           the existing recap, not chat
    {'step': 'attach', 'upload': True, 'agent', 'side', 'kind', 'ending',
     'goes_to': 'chat', 'session': id}
    """
    to = _destination(authorize, scope, agent)
    if kind not in KINDS:
        raise ValueError('unknown kind')
    if choice is not None and choice not in CHOICES:
        raise ValueError('unknown choice')
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
        raise ValueError('size must be a whole number of bytes above zero')
    ending = _ending(name)
    if to is None:
        return _pick()
    if kind == 'call' and to != 'punch':
        raise ValueError('a call recording is a work item')
    allowed = {'photo': PHOTOS, 'file': FILES, 'call': MEDIA + NOTES}[kind]
    if ending not in allowed:
        raise ValueError('that kind of file is not accepted here')

    same = dict(agent=to, side=SIDE[to], kind=kind, ending=ending)
    looks_like_call = to == 'punch' and (kind == 'call' or ending in MEDIA)
    if not looks_like_call:
        if choice is not None:
            raise ValueError('no recap is offered for this')
        if size > CHAT_MAX:
            raise ValueError('too large to attach')
        return _attach(read_session, same)

    fits = [c for c, limit in (('recap', RECAP_MEDIA_MAX if ending in MEDIA else RECAP_NOTES_MAX),
                               ('attach', CHAT_MAX)) if size <= limit]
    if not fits:
        raise ValueError('too large for the recap and too large to attach')
    if choice is None:
        return dict(same, step='offer_recap', upload=False, title=OFFER_TITLE, text=OFFER,
                    choices=[dict(choice=c, label=LABELS[c]) for c in fits])
    if choice not in fits:
        raise ValueError('too large for that choice')
    if choice == 'recap':
        return dict(same, step='recap', upload=True, goes_to='post_meeting',
                    source='recording' if ending in MEDIA else 'notes')
    return _attach(read_session, same)


def _attach(read_session, same):
    session = read_session(same['agent'])
    if not isinstance(session, dict) or session.get('agent') != same['agent'] or session.get('side') != same['side']:
        raise ValueError('that chat belongs to the other side')
    if not session.get('id'):
        raise ValueError('no open chat to attach to')
    return dict(same, step='attach', upload=True, goes_to='chat', session=session['id'])
