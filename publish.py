import json
import unicodedata
from datetime import datetime, timezone
from pathlib import Path


def key(text):
    return ''.join(c for c in unicodedata.normalize('NFKC', text).casefold() if c.isalnum())


def validate(row):
    if not isinstance(row, list) or len(row) != 5 or not all(
        isinstance(x, str) and key(x) for x in row
    ) or len(set(map(key, row[1:]))) != 4:
        raise ValueError(f'Invalid question or repeated answer: {row!r}')


def publish(root=Path("."), generate=False):
    today = datetime.now(timezone.utc).date().isoformat()
    stamp = root / 'last-release.txt'
    if stamp.exists() and stamp.read_text().strip() == today:
        print('Already published today')
        return
    live = root / 'docs/questions.json'
    queue = root / 'queue.json'
    bank = json.loads(live.read_text())
    rows = json.loads(queue.read_text())
    seen = set()
    for row in bank:
        validate(row)
        if key(row[0]) in seen:
            raise ValueError('Duplicate in live bank')
        seen.add(key(row[0]))
    fresh = []
    for row in rows:
        validate(row)
        identity = key(row[0])
        if identity not in seen:
            fresh.append(row)
            seen.add(identity)
    if generate and len(fresh) < 100:
        from generate import fill
        fill(bank, fresh, validate, key)
    if len(fresh) < 100:
        print(f'::warning::Only {len(fresh)} unique questions queued. Need 100 to publish.')
        return
    for path, data in [(live, bank + fresh[:100]), (queue, fresh[100:])]:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    stamp.write_text(today + '\n')


if __name__ == '__main__':
    publish(generate=True)
