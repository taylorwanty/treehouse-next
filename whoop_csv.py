"""Unmounted Caesar reader. Turns the file Taylor downloads from Whoop into daily rows.

Personal side only: never call this from a Punch route. Health readings are
Caesar's alone; a file marked for the work side is refused, so nothing crosses.

GATE (Taylor decides): keeping these rows is new health storage, which needs
his approval (Dec 23 Health plan). This reader opens no file, makes no
connection, saves nothing and sends nothing. It is handed the text of a file
he downloaded himself and returns rows for the caller to keep once he agrees.

Rules (Dec 24 build queue and prototype, "Whoop: File you download"):
- One row per day: recovery, sleep, load (Whoop's "Day Strain") and heart-rate
  variability, with resting heart rate, sleep need and sleep debt when the
  file has them. The row's names say nothing about the band, so the Health
  page reads a new band's rows the same way.
- A bad row is reported and left out, never guessed: no number is rounded
  into range, no date is repaired, and of two different rows for one day
  neither is picked.
- An empty cell is "not known", never zero.
- A report names the line, the reason and the column. It never repeats a
  reading, so a log of bad rows holds no health data.
- Only the columns named in COLUMNS are read. Anything else in the file (skin
  temperature, journal answers, and so on) is not kept.
"""
import csv
import io
from datetime import date, datetime

MAX_BYTES = 5_000_000
MAX_ROWS = 5_000
DEVICE = 'whoop'
SOURCE = 'file_download'
LOAD_OF = 21          # Whoop's strain runs 0 to 21
# heading in the file (lower case, single spaces) -> what it is here
COLUMNS = {
    'cycle start time': 'started', 'wake onset': 'woke',
    'recovery score %': 'recovery', 'day strain': 'load',
    'heart rate variability (ms)': 'hrv_ms', 'resting heart rate (bpm)': 'resting_hr',
    'asleep duration (min)': 'sleep_minutes', 'sleep performance %': 'sleep_percent',
    'sleep need (min)': 'sleep_need_minutes', 'sleep debt (min)': 'sleep_debt_minutes',
}
READINGS = ('recovery', 'sleep_minutes', 'load', 'hrv_ms')            # the four the queue names
EXTRAS = ('sleep_percent', 'sleep_need_minutes', 'sleep_debt_minutes', 'resting_hr')
RANGES = {'recovery': (0, 100), 'sleep_percent': (0, 100), 'load': (0, LOAD_OF), 'hrv_ms': (1, 500),
          'resting_hr': (20, 250), 'sleep_minutes': (0, 1440), 'sleep_need_minutes': (0, 1440),
          'sleep_debt_minutes': (0, 1440)}
REASONS = ('wrong_cell_count', 'no_date', 'bad_date', 'future_day', 'not_a_number', 'out_of_range',
           'no_readings', 'duplicate_day')


def _day(value):
    if not isinstance(value, str):
        raise ValueError('invalid date')
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError('invalid date')
    return value


def _heading(cell):
    return ' '.join(cell.replace('\ufeff', '').split()).casefold()


def _when(cell):
    """'2026-12-24 06:31:05' -> datetime, exactly as written. Raises ValueError."""
    when = datetime.fromisoformat(cell)
    if when.tzinfo is not None:
        when = when.replace(tzinfo=None)   # the clock time as written; nothing is converted
    return when


def _ok(cell):
    try:
        _when(cell)
    except ValueError:
        return False
    return True


def _number(cell):
    value = float(cell)
    if value != value or value in (float('inf'), float('-inf')):
        raise ValueError('not a number')
    return int(value) if value == int(value) else value


def _owner(authorize):
    if authorize() is not True:
        raise PermissionError('owner required')


def read_whoop_file(*, authorize, read_file, today):
    """read_file() -> {'side': 'personal', 'name': file name, 'text': the file's contents,
                       'downloaded_on': 'YYYY-MM-DD'}
    The text is Whoop's daily export (physiological_cycles.csv), comma separated,
    first line the headings. today: 'YYYY-MM-DD', phone local date.

    Returns {'side': 'personal', 'agent': 'caesar', 'device': 'whoop', 'source': 'file_download',
             'file': name, 'as_of': downloaded_on, 'load_of': 21,
             'rows': [{'day', 'recovery', 'sleep_minutes', 'load', 'hrv_ms', 'sleep_percent',
                       'sleep_need_minutes', 'sleep_debt_minutes', 'resting_hr',   number or None
                       'woke_at': 'YYYY-MM-DDTHH:MM' or None, 'load_of': 21,
                       'source': 'file_download', 'as_of', 'line', 'side': 'personal'}],  oldest first
             'bad': [{'line', 'reason': one of REASONS, 'column': heading or None}],
             'repeats': identical second copies of a day, left out without a report,
             'columns_missing': names from COLUMNS the file does not have,
             'first_day', 'last_day': 'YYYY-MM-DD' or None,
             'days_missing': days between first and last with no row}.
    Raises ValueError when the file is not this export at all: no headings, no
    "Cycle start time" column, none of the four readings, a heading twice, too large.
    """
    _owner(authorize)
    _day(today)
    got = read_file()
    if not isinstance(got, dict):
        raise ValueError('the file must be a dictionary')
    if got.get('side') != 'personal':
        raise ValueError('personal records only')
    text, as_of = got.get('text'), _day(got.get('downloaded_on'))
    if as_of > today:
        raise ValueError('downloaded_on is after today')
    if not isinstance(text, str):
        raise ValueError('text must be text')
    if len(text.encode('utf-8')) > MAX_BYTES:
        raise ValueError('file too large')
    name = ' '.join(str(got.get('name') or '').split()) or None

    lines = list(csv.reader(io.StringIO(text)))
    while lines and not any(cell.strip() for cell in lines[-1]):
        lines.pop()
    if not lines:
        raise ValueError('empty file')
    if len(lines) - 1 > MAX_ROWS:
        raise ValueError('too many rows')
    headings = [_heading(cell) for cell in lines[0]]
    where = {}
    for n, heading in enumerate(headings):
        if heading in COLUMNS:
            if COLUMNS[heading] in where:
                raise ValueError('a heading appears twice')
            where[COLUMNS[heading]] = n
    if 'started' not in where:
        raise ValueError('not the daily export: no "Cycle start time" column')
    if not any(key in where for key in READINGS):
        raise ValueError('not the daily export: none of the four readings')
    label = {key: lines[0][n].replace('\ufeff', '').strip() for key, n in where.items()}

    bad, parsed = [], []

    def report(line, reason, key=None):
        bad.append(dict(line=line, reason=reason, column=label.get(key)))

    for line, cells in enumerate(lines[1:], start=2):
        if not any(cell.strip() for cell in cells):
            continue
        if len(cells) != len(headings):
            report(line, 'wrong_cell_count')
            continue
        cell = {key: cells[n].strip() for key, n in where.items()}
        if not cell['started']:
            report(line, 'no_date', 'started')
            continue
        if not _ok(cell['started']):
            report(line, 'bad_date', 'started')
            continue
        if cell.get('woke') and not _ok(cell['woke']):
            report(line, 'bad_date', 'woke')
            continue
        started = _when(cell['started'])
        woke = _when(cell['woke']) if cell.get('woke') else None
        day = (woke or started).date().isoformat()
        if day > today:
            report(line, 'future_day', 'woke' if woke else 'started')
            continue
        row, wrong = dict(day=day), None
        for key in READINGS + EXTRAS:
            raw = cell.get(key)
            if not raw:
                row[key] = None
                continue
            try:
                value = _number(raw)
            except ValueError:
                wrong = ('not_a_number', key)
                break
            low, high = RANGES[key]
            if not low <= value <= high:
                wrong = ('out_of_range', key)
                break
            row[key] = value
        if wrong:
            report(line, *wrong)
            continue
        if all(row[key] is None for key in READINGS):
            report(line, 'no_readings')
            continue
        row.update(woke_at=woke.strftime('%Y-%m-%dT%H:%M') if woke else None, load_of=LOAD_OF,
                   source=SOURCE, as_of=as_of, line=line, side='personal')
        parsed.append(row)

    by_day, repeats = {}, 0
    for row in parsed:
        by_day.setdefault(row['day'], []).append(row)
    rows = []
    for day in sorted(by_day):
        same = by_day[day]
        first = {k: v for k, v in same[0].items() if k != 'line'}
        if all({k: v for k, v in other.items() if k != 'line'} == first for other in same[1:]):
            rows.append(same[0])
            repeats += len(same) - 1
        else:
            for other in same:
                report(other['line'], 'duplicate_day', 'started')
    bad.sort(key=lambda b: b['line'])

    first_day = rows[0]['day'] if rows else None
    last_day = rows[-1]['day'] if rows else None
    missing = 0
    if rows:
        missing = (date.fromisoformat(last_day) - date.fromisoformat(first_day)).days + 1 - len(rows)
    return dict(side='personal', agent='caesar', device=DEVICE, source=SOURCE, file=name, as_of=as_of,
                load_of=LOAD_OF, rows=rows, bad=bad, repeats=repeats,
                columns_missing=sorted(set(COLUMNS.values()) - set(where)),
                first_day=first_day, last_day=last_day, days_missing=missing)

