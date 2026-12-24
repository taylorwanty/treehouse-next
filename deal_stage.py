"""Unmounted Punch helper. Deal stages and stage proposals.

propose_stage never changes anything. It returns a proposal for Taylor to confirm.
propose_portfolio is the same for a closed deal: Punch proposes moving it to
Portfolio and Taylor confirms (Taylor, Dec 24). Nothing moves by itself.
"""
import re

# What a record of the wrong shape (a missing field, text where a list belongs) would raise.
# Every public function turns these into a ValueError, so a bad record is refused, never a crash.
_SHAPE = (KeyError, TypeError, AttributeError, IndexError, OverflowError)

STAGES = ('intro_call', 'diligence_list_sent', 'data_room_review', 'investor_call',
          'term_sheet_out', 'underwriting_and_loan_docs', 'closed')
LABELS = dict(zip(STAGES, ('Intro call', 'Diligence list sent', 'Data room review', 'Investor call',
                           'Term sheet out', 'Underwriting and loan docs', 'Closed')))
# Who has the next move once a deal reaches each stage.
DEFAULT_MOVE = dict(zip(STAGES, ('you', 'them', 'you', 'you', 'them', 'you', 'done')))
FLAGS = ('active', 'stalled', 'passed')
MAX_NOTE = 5000  # a longer note is not judged: the rules below slow down badly on very long text
TO_PORTFOLIO = 'Closed. Ready to move to Portfolio'  # the prototype's words

_RULES = (
    ('closed', r'\b(closed|funded)\b'),
    ('underwriting_and_loan_docs', r'\bsigned\b'),
    ('term_sheet_out', r'\b(sent|send|issued)\b.*\bterm sheet\b'),
    ('term_sheet_out', r'\b(spoke|talked|call(ed)?)\b.*\binvestor\b'),
    ('data_room_review', r'\bdata room\b.*\b(open|opened|access|live)\b|\b(open|opened|got)\b.*\bdata room\b'),
    ('diligence_list_sent', r'\bsent\b.*\b(diligence|list)\b'),
)


def _work(*records):
    """A record marked for the personal side is refused, so nothing crosses. No mark means work."""
    for r in records:
        if isinstance(r, dict) and r.get('side', 'work') != 'work':
            raise ValueError('work records only')


def propose_stage(text, current):
    """Returns {'from', 'to', 'label', 'needs_confirmation': True} or None."""
    try:
        if current not in STAGES:
            raise ValueError('unknown stage')
        if not isinstance(text, str) or not text.strip() or len(text) > MAX_NOTE:
            return None
        low = text.lower()
        if re.search(r"\b(not|no|never)\b|n['’]t\b", low):
            return None  # "the data room isn't open yet" must never move a deal
        for stage, pattern in _RULES:
            if re.search(pattern, low):
                if STAGES.index(stage) <= STAGES.index(current):
                    return None  # the stage it is at, or an earlier one: a note never moves a deal backwards
                return dict(to=stage, label=LABELS[stage], needs_confirmation=True, **{'from': current})
        return None
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def propose_portfolio(deal):
    """deal: {'id', 'stage', 'flag', 'in_portfolio': bool}
    Returns {'deal', 'move': 'to_portfolio', 'label', 'needs_confirmation': True} for a closed
    deal that is not in Portfolio yet, else None. A stalled or passed deal is never proposed."""
    try:
        _work(deal)
        if whose_move(deal['stage'], deal.get('flag', 'active')) != 'done' or deal.get('in_portfolio') is True:
            return None
        return dict(deal=deal['id'], move='to_portfolio', label=TO_PORTFOLIO, needs_confirmation=True)
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def whose_move(stage, flag='active'):
    try:
        if stage not in STAGES or flag not in FLAGS:
            raise ValueError('unknown stage or flag')
        return flag if flag != 'active' else DEFAULT_MOVE[stage]
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error


def group_for_view(deals):
    """deals: [{'id', 'stage', 'flag'}]. Passed deals are hidden; order is kept."""
    try:
        out = {'you': [], 'them': [], 'stalled': [], 'done': []}
        for d in deals:
            _work(d)
            move = whose_move(d['stage'], d.get('flag', 'active'))
            if move != 'passed':
                out[move].append(d['id'])
        return out
    except _SHAPE as error:
        raise ValueError('a record is not in the shape this reads: %r' % (error,)) from error
