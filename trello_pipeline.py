"""Unmounted Punch reader. Taylor's seven deal stages matched to the lists of his Trello board.

Work side only: never call this from a Caesar route. It holds no credentials
and makes no connection: lists and cards come from Punch's readers, and a card
move is only ever handed back as one change for the caller to carry out after
Taylor confirms. Nothing here writes to Trello.

GATE (Taylor decided Dec 24 that Treehouse should connect to Trello; setting
that up is his and Punch's, on the Mac). Until then this runs on made-up lists.

Already in the Dec 18 app, and not rebuilt here: the Trello boundary itself
(`release/scoped_trello.py`, fixed board and list ids, and
`release/trello_actions.py`, at most one write and no retry). New here: which
list is which stage, cards read as deals, and a card move as a proposal.

Rules (Dec 24 prototype, "Your Trello pipeline board would stay in step with
this", and the queue):
- A list is a stage only when its name is the stage's name, or when Taylor has
  pinned that list to the stage. A near match is never guessed: it is listed
  as unmatched for him to pin.
- A stage with no list, or with two, is not ready. A card is never moved to it.
- One record per action: a confirmed move is one change, with a key, and the
  same key is never handed back twice.
- A card that changed on the board after the proposal was made is not moved;
  the proposal is made again from what the board says now.
- Only a card's name, list and last-changed time are read. Its description,
  attachments and comments are not, so no diligence file, financials or term
  sheet can ride along.
"""
import re

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

STAGES = ('intro_call', 'diligence_list_sent', 'data_room_review', 'investor_call',
          'term_sheet_out', 'underwriting_and_loan_docs', 'closed')          # deal_stage.STAGES
LABELS = dict(zip(STAGES, ('Intro call', 'Diligence list sent', 'Data room review', 'Investor call',
                           'Term sheet out', 'Underwriting and loan docs', 'Closed')))
_ID = re.compile(r'[0-9a-f]{24}')                                               # as release/scoped_trello.py
_REVISION = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z')
_DAY = re.compile(r'\d{4}-\d{2}-\d{2}')
MAX_TITLE = 200


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _id(value, name):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError(name + ' must be a 24-character id')
    return value


def _plain(text):
    return re.sub(r'[^a-z0-9]+', ' ', str(text).casefold()).strip()


def _map(read_lists, pinned):
    """One read of the board's lists. Returns (board_id, {stage: list id or None}, clash, unmatched)."""
    board = read_lists()
    if not isinstance(board, dict):
        raise ValueError('the board must be a dictionary')
    _work(board)
    board_id = _id(board.get('board_id'), 'board_id')
    lists, seen = [], set()
    for entry in board['lists']:
        _work(entry)
        _id(entry.get('id'), 'list id')
        if entry['id'] in seen:
            raise ValueError('duplicate list')
        seen.add(entry['id'])
        if entry.get('closed') is not True:
            lists.append(entry)
    open_ids = {entry['id'] for entry in lists}

    pinned = dict(pinned or {})
    for stage, list_id in pinned.items():
        if stage not in STAGES:
            raise ValueError('unknown stage')
        _id(list_id, 'pinned list id')
    if len(set(pinned.values())) != len(pinned):
        raise ValueError('one list pinned to two stages')

    by_name = {_plain(label): stage for stage, label in LABELS.items()}
    found = {stage: [] for stage in STAGES}
    unmatched = []
    for entry in lists:
        if entry['id'] in pinned.values():
            continue
        stage = by_name.get(_plain(entry.get('name', '')))
        if stage is None or stage in pinned:
            unmatched.append(dict(id=entry['id'], name=' '.join(str(entry.get('name', '')).split())))
        else:
            found[stage].append(entry['id'])
    stages, clash = {}, []
    for stage in STAGES:
        if stage in pinned:
            stages[stage] = pinned[stage] if pinned[stage] in open_ids else None
        elif len(found[stage]) == 1:
            stages[stage] = found[stage][0]
        else:
            stages[stage] = None
            if found[stage]:
                clash.append(stage)
    return board_id, stages, clash, unmatched


def stage_map(*, authorize, read_lists, pinned=None):
    """read_lists() -> {'board_id', 'lists': [{'id', 'name', 'closed': bool}]}
    pinned: {stage: list id} that Taylor has confirmed, for lists named differently.

    Returns {'board_id', 'stages': [{'stage', 'label', 'list_id': id or None, 'pinned': bool}] in order,
             'missing': [stages with no list], 'clash': [stages with two lists of that name],
             'unmatched': [{'id', 'name'}] open lists that are no stage, for him to pin or leave,
             'ready': True when all seven stages have exactly one open list}.
    An archived list is not a stage, even when pinned."""
    try:
        _owner(authorize)
        board_id, stages, clash, unmatched = _map(read_lists, pinned)
        return dict(board_id=board_id,
                    stages=[dict(stage=s, label=LABELS[s], list_id=stages[s], pinned=s in (pinned or {})) for s in STAGES],
                    missing=[s for s in STAGES if stages[s] is None and s not in clash], clash=clash,
                    unmatched=unmatched, ready=all(stages[s] for s in STAGES))
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def _cards(read_cards, board_id):
    out, seen = {}, set()
    for card in read_cards():
        _work(card)
        _id(card.get('id'), 'card id')
        if card['id'] in seen:
            raise ValueError('duplicate card')
        seen.add(card['id'])
        if card.get('board_id') != board_id:
            raise ValueError('a card from another board')
        _id(card.get('list_id'), 'list id')
        if not isinstance(card.get('revision'), str) or not _REVISION.fullmatch(card['revision']):
            raise ValueError('a card needs its last-changed time')
        title = ' '.join(str(card.get('name') or '').split())
        if not title or len(title) > MAX_TITLE:
            raise ValueError('a card needs a name of sensible length')
        out[card['id']] = dict(card_id=card['id'], title=title, list_id=card['list_id'],
                               revision=card['revision'], closed=card.get('closed') is True)
    return out


def board_deals(*, authorize, read_lists, read_cards, pinned=None):
    """read_cards() -> [{'id', 'board_id', 'list_id', 'name', 'revision': last-changed time, 'closed': bool}]
    Returns {'board_id', 'ready': bool,
             'deals': [{'card_id', 'title', 'stage', 'label', 'revision'}] in stage order, then by title,
             'elsewhere': open cards on lists that are no stage, 'archived': archived cards left out}."""
    try:
        _owner(authorize)
        board_id, stages, _, _ = _map(read_lists, pinned)
        where = {list_id: stage for stage, list_id in stages.items() if list_id}
        deals, elsewhere, archived = [], 0, 0
        for card in _cards(read_cards, board_id).values():
            if card['closed']:
                archived += 1
            elif card['list_id'] not in where:
                elsewhere += 1
            else:
                stage = where[card['list_id']]
                deals.append(dict(card_id=card['card_id'], title=card['title'], stage=stage, label=LABELS[stage],
                                  revision=card['revision']))
        deals.sort(key=lambda d: (STAGES.index(d['stage']), d['title'].casefold(), d['card_id']))
        return dict(board_id=board_id, ready=all(stages.values()), deals=deals, elsewhere=elsewhere, archived=archived)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def _key(card_id, to_list, revision):
    return '%s:%s:%s' % (card_id, to_list, revision)


def propose_card_move(*, authorize, read_lists, read_cards, card_id, to_stage, today, pinned=None):
    """After a stage change Taylor has seen (deal_stage.propose_stage), the matching card move.
    Returns {'action_key', 'card_id', 'board_id', 'title', 'from', 'to', 'from_list', 'to_list',
             'revision', 'label': 'Move <title> to <stage>', 'proposed_on', 'needs_confirmation': True},
    or None when the card is already on that stage's list. Nothing moves.
    Raises ValueError for a card that is not on a stage list, an archived card, or a stage with no
    single list on the board."""
    try:
        _owner(authorize)
        if to_stage not in STAGES:
            raise ValueError('unknown stage')
        if not isinstance(today, str) or not _DAY.fullmatch(today):
            raise ValueError('today must be YYYY-MM-DD')
        board_id, stages, _, _ = _map(read_lists, pinned)
        card = _cards(read_cards, board_id).get(_id(card_id, 'card id'))
        if card is None:
            raise ValueError('unknown card')
        if card['closed']:
            raise ValueError('an archived card is not moved')
        where = {list_id: stage for stage, list_id in stages.items() if list_id}
        if card['list_id'] not in where:
            raise ValueError('the card is not on a stage list')
        if stages[to_stage] is None:
            raise ValueError('the board has no single list for that stage')
        if where[card['list_id']] == to_stage:
            return None
        return {'action_key': _key(card['card_id'], stages[to_stage], card['revision']),
                'card_id': card['card_id'], 'board_id': board_id, 'title': card['title'],
                'from': where[card['list_id']], 'to': to_stage, 'from_list': card['list_id'],
                'to_list': stages[to_stage], 'revision': card['revision'],
                'label': 'Move %s to %s' % (card['title'], LABELS[to_stage]),
                'proposed_on': today, 'needs_confirmation': True}
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def confirm_card_move(*, authorize, read_lists, read_cards, proposal, confirmed, done_keys=(), pinned=None):
    """Taylor's answer to a proposal. Returns the one change for the caller to carry out:
    {'change': 'move_card', 'action_key', 'card_id', 'board_id', 'to_list', 'expect_revision'},
    or None when he did not confirm, when this action was already carried out (its key is in
    done_keys), or when the card is already on that list.
    Raises ValueError when the board no longer matches the proposal (the card changed, was
    archived, or the list is no longer that stage): propose again from the board as it is."""
    try:
        _owner(authorize)
        _work(proposal)
        if proposal.get('needs_confirmation') is not True or proposal.get('to') not in STAGES:
            raise ValueError('not a card move proposal')
        if confirmed is not True:
            return None
        board_id, stages, _, _ = _map(read_lists, pinned)
        card = _cards(read_cards, board_id).get(_id(proposal.get('card_id'), 'card id'))
        key = proposal.get('action_key')
        if card is None or proposal.get('board_id') != board_id:
            raise ValueError('the card is not on this board')
        if key in tuple(done_keys):
            return None
        if card['list_id'] == proposal.get('to_list') and stages[proposal['to']] == card['list_id']:
            return None
        if (card['closed'] or card['revision'] != proposal.get('revision') or card['list_id'] != proposal.get('from_list')
                or stages[proposal['to']] != proposal.get('to_list')
                or key != _key(card['card_id'], proposal.get('to_list'), card['revision'])):
            raise ValueError('the board changed since this was proposed')
        return dict(change='move_card', action_key=key, card_id=card['card_id'], board_id=board_id,
                    to_list=proposal['to_list'], expect_revision=card['revision'])
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def out_of_step(*, authorize, read_lists, read_cards, read_deals, pinned=None):
    """Where Treehouse's deals and the board disagree, for Taylor to settle. Nothing is changed.
    read_deals() -> [{'id', 'stage', 'card_id': id or None}]
    Returns [{'deal', 'card_id', 'here': stage, 'board': stage or None,
              'why': 'stage_differs' | 'not_on_a_stage_list' | 'card_archived' | 'card_missing' | 'no_card'}]
    in the order the deals were read. A deal in step is left out."""
    try:
        _owner(authorize)
        board_id, stages, _, _ = _map(read_lists, pinned)
        where = {list_id: stage for stage, list_id in stages.items() if list_id}
        cards = _cards(read_cards, board_id)
        out, seen = [], set()
        for deal in read_deals():
            _work(deal)
            if deal['stage'] not in STAGES:
                raise ValueError('unknown stage')
            if deal['id'] in seen:
                raise ValueError('duplicate deal')
            seen.add(deal['id'])
            card_id = deal.get('card_id')
            card = cards.get(_id(card_id, 'card id')) if card_id is not None else None
            on_board = where.get(card['list_id']) if card else None
            why = ('no_card' if card_id is None else 'card_missing' if card is None
                   else 'card_archived' if card['closed'] else 'not_on_a_stage_list' if on_board is None
                   else 'stage_differs' if on_board != deal['stage'] else None)
            if why:
                out.append(dict(deal=deal['id'], card_id=card_id, here=deal['stage'],
                                board=on_board if why == 'stage_differs' else None, why=why))
        return out
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
