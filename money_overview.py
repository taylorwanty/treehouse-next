"""Unmounted Caesar reader. The Money page, as rules only. A later idea.

Personal side only: never call this from a Punch route. A record from the work
side is refused, so nothing crosses. Punch never sees real money data; wire
this with made-up totals only.

GATE (Taylor decides, each time): no account is connected by this file or by
anyone using it. It makes no connection, holds no credentials, opens no file
and moves no money. Each connection needs Taylor's own OK, and the separate
protected storage it would read from does not exist yet (build plan, last
stage). Until then every function here has nothing real to read.

Rules (Dec 24 prototype, "Money": "A later idea. Every connection would be
read-only and need your OK."):
- Every account is read-only. An account that says anything else stops the
  page; nothing here can pay, transfer, buy, sell or trade.
- Each connection needs his OK. An account without the day he said yes is not
  shown and not added up; the page only says it is waiting.
- Summaries only. A reader hands over one total per account and one total per
  kind of spending. A record carrying an account number, a transaction, a
  holding or a sign-in detail is refused whole, not trimmed.
- No number is invented. A total is given only when every part of it is known;
  otherwise it is left out and the page says which part is missing. Nothing is
  estimated, projected or filled in from an earlier day.
- Caesar's model gets a few short sentences ("Dining is up this month") with
  no amounts, account names or dates.
- Company stock is shown and never gets a trade idea.
"""
import re
from datetime import date

KINDS = ('cash', 'brokerage', 'retirement', 'company_stock', 'credit_card')
INVESTMENTS = ('brokerage', 'retirement', 'company_stock')
READ_ONLY = 'read_only'
NO_TRADE_IDEAS = ('company_stock',)
ACCOUNT_FIELDS = ('id', 'label', 'kind', 'balance_cents', 'as_of', 'access', 'approved_on', 'side')
SPENDING_FIELDS = ('category', 'cents', 'last_month_cents', 'side')
MAX_CATEGORIES = 12
CHANGE = 0.10        # spending further than this from last month is "up" or "down"
MAX_LINES = 3        # sentences handed to Caesar's model
LATER_NOTE = 'A later idea. Every connection would be read-only and need your OK.'
PRIVACY_NOTE = ('Each account sits in its own locked space on your Mac. A program there adds things up. '
                'Caesar\u2019s AI model gets only a short summary, never account numbers or transactions.')
STOCK_NOTE = 'Company stock is shown but never gets a trade idea.'
WAITING = 'Waiting for your OK'
UNKNOWN = 'Not known right now'
_MONTH = re.compile(r'\d{4}-(0[1-9]|1[0-2])')
_NAME = re.compile(r'[A-Za-z][A-Za-z &\-]{0,29}')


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


def _day(text):
    if not isinstance(text, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(text)
    if day.isoformat() != text:
        raise ValueError('invalid date')
    return text


def _text(value):
    return ' '.join(value.split()) if isinstance(value, str) else ''


def _cents(value, name, least=None):
    """Whole cents or None. Never a float, never text: a number is not tidied into one."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError('%s must be whole cents' % name)
    if least is not None and value < least:
        raise ValueError('%s is out of range' % name)
    return value


def _usd(cents):
    """'$8,200', '\u2212$2,300', '$118.50'. Whole dollars drop the cents, as the prototype writes them."""
    dollars, rest = divmod(abs(cents), 100)
    text = '${:,}'.format(dollars) + ('.%02d' % rest if rest else '')
    return ('\u2212' if cents < 0 else '') + text


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def _only(record, allowed, what):
    """Summaries only: a record with anything beyond its few fields is refused whole."""
    if not isinstance(record, dict):
        raise ValueError('%s must be a dictionary' % what)
    extra = sorted(set(record) - set(allowed))
    if extra:
        raise ValueError('%s carries more than a summary: %s' % (what, ', '.join(extra)))
    if record.get('side', 'personal') != 'personal':
        raise ValueError('personal records only')


def _read(read_money, today):
    """One read. Returns (approved accounts, labels waiting for his OK, spending, month);
    accounts or spending is None when it could not be read."""
    _day(today)
    got = read_money()
    if not isinstance(got, dict):
        raise ValueError('money must be a dictionary')
    if got.get('side') != 'personal':
        raise ValueError('personal records only')

    accounts, waiting = None, []
    if got.get('accounts') is not None:
        accounts, seen = [], set()
        for a in _rows(got['accounts'], 'accounts'):
            _only(_need(a, 'id', 'kind', 'label'), ACCOUNT_FIELDS, 'an account')
            if a.get('access') != READ_ONLY:
                raise ValueError('every account is read-only')
            if a['kind'] not in KINDS:
                raise ValueError('unknown kind of account')
            label = _text(a['label'])
            if not label or re.search(r'\d{4,}', label):
                raise ValueError('an account label is a name, not a number')
            if a['id'] in seen:
                raise ValueError('duplicate account')
            seen.add(a['id'])
            approved = a.get('approved_on')
            if approved is None:
                waiting.append(label)      # the name only: no balance is read for it
                continue
            if _day(approved) > today:
                raise ValueError('approved_on is after today')
            balance = _cents(a.get('balance_cents'), 'balance_cents')
            as_of = a.get('as_of')
            if balance is not None:
                if as_of is None:
                    raise ValueError('a balance needs its date')
                if _day(as_of) > today:
                    raise ValueError('as_of is after today')
            accounts.append(dict(id=a['id'], label=label, kind=a['kind'], balance_cents=balance,
                                 as_of=as_of if balance is not None else None))

    spending, month = None, got.get('spending_month')
    if got.get('spending') is not None:
        if not isinstance(month, str) or not _MONTH.fullmatch(month):
            raise ValueError('spending needs its month, YYYY-MM')
        if month > today[:7]:
            raise ValueError('spending_month is after today')
        if len(_rows(got['spending'], 'spending')) > MAX_CATEGORIES:
            raise ValueError('too many kinds of spending for a summary')
        spending, seen = [], set()
        for s in got['spending']:
            _only(_need(s, 'category'), SPENDING_FIELDS, 'a spending row')
            category = _text(s['category'])
            if not _NAME.fullmatch(category):
                raise ValueError('a kind of spending is a plain name')
            if category.lower() in seen:
                raise ValueError('duplicate kind of spending')
            seen.add(category.lower())
            spending.append(dict(category=category, cents=_cents(s.get('cents'), 'cents', 0),
                                 last_month_cents=_cents(s.get('last_month_cents'), 'last_month_cents', 0)))
    return accounts, waiting, spending, month


def _total(rows):
    """(total, as of, labels missing). The total is None unless every row has a
    balance; its date is the oldest among them, because it is only as fresh as that."""
    missing = [r['label'] for r in rows if r['balance_cents'] is None]
    if not rows or missing:
        return None, None, missing
    return sum(r['balance_cents'] for r in rows), min(r['as_of'] for r in rows), missing


def _row(a):
    known = a['balance_cents'] is not None
    return dict(id=a['id'], label=a['label'], kind=a['kind'], balance_cents=a['balance_cents'],
                text=_usd(a['balance_cents']) if known else None, as_of=a['as_of'],
                detail=None if known else UNKNOWN, access=READ_ONLY,
                trade_ideas=a['kind'] not in NO_TRADE_IDEAS)


def money_overview(*, authorize, read_money, today):
    """read_money() -> {
         'side': 'personal',
         'accounts': [{'id', 'label': a name such as 'Checking', 'kind': one of KINDS,
                       'balance_cents': whole cents or None, negative for what is owed,
                       'as_of': date of that balance,
                       'access': 'read_only',
                       'approved_on': the day Taylor said yes to this connection, or None}],
         'spending': [{'category': a name such as 'Dining', 'cents', 'last_month_cents' or None}],
         'spending_month': 'YYYY-MM'}
    'accounts' or 'spending' is None or missing when it could not be read. An
    account or a spending row may carry these fields and no others.
    today: 'YYYY-MM-DD', phone local date.

    Returns {'day', 'side': 'personal', 'agent': 'caesar', 'known': bool,
             'note': LATER_NOTE, 'privacy_note', 'stock_note': text or None,
             'accounts': [{'id', 'label', 'kind', 'balance_cents', 'text': '$8,200' or None,
                           'as_of', 'detail': 'Not known right now' or None,
                           'access': 'read_only', 'trade_ideas': bool}],    in the reader's order
             'total_cents': everything together, or None when any account is not known,
             'total_text', 'total_as_of': the oldest balance's date, 'missing': [labels],
             'investments': {'total_cents', 'total_text', 'as_of', 'missing': [labels],
                             'rows': [{'id', 'label', 'balance_cents', 'text',
                                       'percent': share of the investments, or None}]} or None,
             'waiting_for_ok': [labels], 'waiting_line': 'Waiting for your OK: Brokerage' or None,
             'spending': {'month', 'rows': [{'category', 'cents', 'text'}] largest first,
                          'total_cents', 'total_text'} or None}.
    """
    _owner(authorize)
    accounts, waiting, spending, month = _read(read_money, today)
    rows = [_row(a) for a in accounts or ()]
    total, as_of, missing = _total(rows)

    held = [r for r in rows if r['kind'] in INVESTMENTS]
    investments = None
    if held:
        inv_total, inv_as_of, inv_missing = _total(held)
        investments = dict(
            total_cents=inv_total, total_text=None if inv_total is None else _usd(inv_total),
            as_of=inv_as_of, missing=inv_missing,
            rows=[dict(id=r['id'], label=r['label'], balance_cents=r['balance_cents'], text=r['text'],
                       percent=round(100 * r['balance_cents'] / inv_total) if inv_total and inv_total > 0
                       and r['balance_cents'] >= 0 else None) for r in held])

    spent = None
    if spending is not None:
        known = [s for s in spending if s['cents'] is not None]
        known.sort(key=lambda s: (-s['cents'], s['category'].lower()))
        complete = len(known) == len(spending) and known
        spent_total = sum(s['cents'] for s in known) if complete else None
        spent = dict(month=month, rows=[dict(category=s['category'], cents=s['cents'], text=_usd(s['cents']))
                                        for s in known],
                     total_cents=spent_total, total_text=None if spent_total is None else _usd(spent_total))

    return dict(day=today, side='personal', agent='caesar', known=accounts is not None,
                note=LATER_NOTE, privacy_note=PRIVACY_NOTE,
                stock_note=STOCK_NOTE if any(r['kind'] in NO_TRADE_IDEAS for r in rows) else None,
                accounts=rows, total_cents=total, total_text=None if total is None else _usd(total),
                total_as_of=as_of, missing=missing, investments=investments,
                waiting_for_ok=waiting,
                waiting_line='%s: %s' % (WAITING, ', '.join(waiting)) if waiting else None,
                spending=spent)


def summary_for_model(*, authorize, read_money, today):
    """The only thing about money that may be put in front of Caesar's AI model.
    Returns {'side': 'personal', 'agent': 'caesar', 'lines': [text]}: at most
    MAX_LINES sentences such as 'Dining is up this month', the biggest changes
    first. A line has a kind of spending and a direction and nothing else: no
    amount, no account, no date, no digit. A kind with no last month to compare
    against gets no line. Balances are not read for this at all."""
    _owner(authorize)
    _, _, spending, _ = _read(read_money, today)
    changes = []
    for s in spending or ():
        now, before = s['cents'], s['last_month_cents']
        if now is None or not before:
            continue
        change = (now - before) / before
        if abs(change) > CHANGE:
            changes.append((-abs(change), s['category'].lower(),
                            '%s is %s this month' % (s['category'], 'up' if change > 0 else 'down')))
    return dict(side='personal', agent='caesar', lines=[line for _, _, line in sorted(changes)[:MAX_LINES]])


def propose_connection(*, authorize, read_money, label, kind, today):
    """Caesar suggests connecting one account. Returns the proposal, which changes nothing:
    {'label', 'kind', 'access': 'read_only', 'proposed_on', 'side': 'personal', 'agent': 'caesar',
     'needs_confirmation': True, 'needs_taylor': True,
     'line': 'Connect Brokerage, read-only? You set it up yourself; nothing is connected for you.'}
    or None when an account with that name is already there, approved or waiting.
    The connection itself is Taylor's own step on his Mac. This is only the question."""
    _owner(authorize)
    name = _text(label)
    if not name or re.search(r'\d{4,}', name):
        raise ValueError('an account label is a name, not a number')
    if kind not in KINDS:
        raise ValueError('unknown kind of account')
    accounts, waiting, _, _ = _read(read_money, today)
    taken = {a['label'].lower() for a in accounts or ()} | {w.lower() for w in waiting}
    if name.lower() in taken:
        return None
    return dict(label=name, kind=kind, access=READ_ONLY, proposed_on=today, side='personal', agent='caesar',
                needs_confirmation=True, needs_taylor=True,
                line='Connect %s, read-only? You set it up yourself; nothing is connected for you.' % name)


def confirm_connection(*, authorize, proposal, confirmed, today):
    """Taylor answers one proposal. confirmed must be exactly True for a yes.
    Returns the record of his OK for the caller to save:
    {'label', 'kind', 'access': 'read_only', 'approved_on': today, 'side': 'personal', 'agent': 'caesar'},
    or None when he did not say yes. One yes covers one account: there is no
    way here to approve several, or to approve anything but read-only."""
    _owner(authorize)
    _day(today)
    if not isinstance(proposal, dict):
        raise ValueError('proposal must be a dictionary')
    if proposal.get('side', 'personal') != 'personal':
        raise ValueError('personal records only')
    if proposal.get('needs_confirmation') is not True or proposal.get('access') != READ_ONLY:
        raise ValueError('not a read-only proposal')
    if proposal.get('kind') not in KINDS or not _text(proposal.get('label')):
        raise ValueError('not a proposal for one account')
    if _day(proposal.get('proposed_on')) > today:
        raise ValueError('proposed_on is after today')
    if confirmed is not True:
        return None
    return dict(label=_text(proposal['label']), kind=proposal['kind'], access=READ_ONLY, approved_on=today,
                side='personal', agent='caesar')
