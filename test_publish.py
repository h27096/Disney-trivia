import tempfile
import unittest
from publish import Path, json, publish


class Release(unittest.TestCase):
    def test_batch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'docs').mkdir()
            live = root / 'docs/questions.json'
            queue = root / 'queue.json'
            rows = [[f'Question {i}?', 'a', 'b', 'c', 'd'] for i in range(202)]
            live.write_text(json.dumps([rows[0]]))
            queue.write_text(json.dumps(rows[:100]))
            publish(root)
            self.assertEqual(json.loads(live.read_text()), rows[:1])
            queue.write_text(json.dumps([['QUESTION 1!', 'a','b','c','d']] + rows))
            publish(root)
            publish(root)
            self.assertEqual(len(json.loads(live.read_text())), 101)
            self.assertEqual(json.loads(queue.read_text()), rows[101:])

    def test_generated_batch(self):
        from generate import fill
        from publish import validate, key
        bank = [['Who owns the green striped umbrella?', 'Sue','Paul','Dan','Jo']]
        def fake(count, existing):
            yield ['broken']
            yield ['WHO owns the green striped umbrella!', 'Sue','Paul','Dan','Jo']
            yield ['Who owns a striped green umbrella?', 'Sue','Paul','Dan','Jo']
            for i in range(100):
                yield [f'Question {i}?','A','B','C','D']
        fresh = []
        fill(bank, fresh, validate, key, fake)
        self.assertEqual(len(fresh),100)
        self.assertEqual(fresh[-1][0], 'Question 99?')

    def test_reserve(self):
        from publish import key, validate
        from generate import fill
        bank = json.loads(Path('docs/questions.json').read_text())
        for day in range(3):
            fresh = []
            fill(bank, fresh, validate, key, lambda *_: [])
            self.assertEqual(len(fresh), 100)
            bank.extend(fresh)
            self.assertEqual(len(set(key(r[0]) for r in bank)), len(bank))
