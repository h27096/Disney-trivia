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
