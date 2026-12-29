import json
import os
import random
import re
import time
import urllib.request
from urllib.error import HTTPError


def candidates(count, existing):
    topics = ['Disney animation', 'Pixar', 'Disney parks worldwide', 'Disney Cruise Line',
              'Disney live action films', 'Disney television animation', 'Disney history',
              'Disney Imagineering', 'Disney shorts', 'Disney film production']
    rng = random.SystemRandom()
    rng.shuffle(topics)
    for attempt in range(18):
        topic = topics[attempt % len(topics)]
        prior = rng.sample(existing, min(25, len(existing)))
        prompt = (f'Write {min(10,count+2)} distinct family-friendly multiple choice trivia questions '
                  f'about {topic}. Choose varied lesser-known subjects. Use only established, '
                  'unambiguous facts, one correct answer each. No lyrics, no spoilers in prompts. '
                  'Return JSON {"rows":[["question?","correct","wrong","wrong","wrong"]]}. '
                  'Avoid these facts: ' + json.dumps([r[0] for r in prior]))
        data = dict(model='openai/gpt-4.1-mini', max_tokens=2000,
                    response_format={'type':'json_object'},
                    messages=[dict(role='user', content=prompt)])
        request = urllib.request.Request('https://models.github.ai/inference/chat/completions',
            data=json.dumps(data).encode(), headers={
                'Authorization':'Bearer ' + os.environ['GH_TOKEN'],
                'Content-Type':'application/json', 'Accept':'application/vnd.github+json'})
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                content = json.load(response)['choices'][0]['message']['content']
            rows = json.loads(content).get('rows', [])
            if isinstance(rows, list):
                print('Received rows', len(rows), flush=True)
                yield from rows
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504):
                raise
            if attempt >= 2:
                return
            time.sleep(15)
        except (json.JSONDecodeError, TimeoutError) as error:
            print(type(error).__name__, str(error)[:80], flush=True)
            if attempt >= 2:
                return


def words(question):
    return set(re.findall(r'\w+', question.casefold())) - set(
        'the a an what which who where when is was are of in on at to for does did name'.split())


def model_fill(bank, fresh, validate, key, source):
    known = bank + fresh
    seen = {key(r[0]) for r in known}
    facts = [(words(r[0]), key(r[1])) for r in known]
    for row in source(100-len(fresh), known):
        try:
            validate(row)
        except ValueError:
            continue
        if any(len(x)>240 or any(ord(c)<32 for c in x) for x in row):
            continue
        identity, tokens, answer = key(row[0]), words(row[0]), key(row[1])
        if identity in seen or not tokens:
            continue
        if any(len(tokens & old) / len(tokens | old) >= (0.4 if answer == prev else 0.85)
               for old, prev in facts):
            continue
        seen.add(identity)
        facts.append((tokens, answer))
        fresh.append(row)
        known.append(row)
        if len(fresh)==100:
            return



def fill(bank, fresh, validate, key, source=candidates):
    from urllib.error import URLError
    try:
        model_fill(bank, fresh, validate, key, source)
    except (URLError, KeyError, TypeError, IndexError, AttributeError, TimeoutError) as error:
        print('Model unavailable:', type(error).__name__)
    if len(fresh) < 100:
        print('Using film reserve for', 100-len(fresh), 'questions')
        reserve(bank, fresh, key)
    for row in fresh:
        validate(row)


def reserve(bank, fresh, key):
    """Build questions from curated film data when model output falls short."""
    from pathlib import Path
    from itertools import combinations, permutations
    films = [line.split('|') for line in Path(__file__).with_name('films.txt').read_text().splitlines()]
    rng = random.SystemRandom()
    seen = {key(row[0]) for row in bank + fresh}
    pool = []
    for year, title, a, b in films:
        others = [f for f in films if f[1] != title]
        years = sorted(others, key=lambda f: abs(int(year)-int(f[0])))[:7]
        pool.append([f'In which year did {title} first premiere?', year,
                     *[f[0] for f in rng.sample(years, 3)]])
        pool.append([f'Which of these films features both {a} and {b}?', title,
                     *[f[1] for f in rng.sample(others, 3)]])
        pool.append([f'Who appears alongside {a} in {title}?', b,
                     *[f[3] for f in rng.sample(others, 3)]])
    rng.shuffle(pool)
    triples = list(combinations(films, 3))
    rng.shuffle(triples)
    for first, middle, last in triples:
        if len(pool) >= len(seen) + 300:
            break
        titles = [f[1] for f in (first, middle, last)]
        choices = [' → '.join(p) for p in permutations(titles)]
        pool.append([f'What is the release order of {", ".join(sorted(titles))}, earliest first?',
                     choices[0], *rng.sample(choices[1:], 3)])
    for row in pool:
        identity = key(row[0])
        if identity not in seen:
            fresh.append(row)
            seen.add(identity)
            if len(fresh) == 100:
                return
    raise RuntimeError('Film reserve exhausted. Add films or queued questions.')
