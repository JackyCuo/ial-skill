"""Cross-domain fixtures use the same build, grade and report paths."""
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/ial-skill/scripts'))
import ial


class SubjectTests(unittest.TestCase):
    def test_subjects(self):
        cases = {
            'computing': ['5', 1],
            'quantum': ['0.64', 0],
            'theory': ['3', 2],
            'history': [1, 0],
        }
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            db = ial.connect(home)
            try:
                for name, picks in cases.items():
                    with self.subTest(name=name):
                        spec = ROOT / 'examples/subjects' / (name + '.json')
                        lesson = json.loads(spec.read_text('utf8'))
                        out = home / (name + '.html')
                        quiz = ial.render(lesson, out)
                        self.assertNotIn('/*DATA*/', out.read_text('utf8'))
                        db.execute('INSERT INTO quizzes VALUES (?,?)',
                                   (quiz['id'], json.dumps(quiz)))
                        response = dict(id=quiz['id'], answers=[[x, None] for x in picks])
                        result = ial.grade(db, response, date.today())
                        self.assertEqual(result['score'], 2)
                scores = ial.report(db, date.today())['scores']
                self.assertEqual(len(scores), 4)
                self.assertEqual(scores['西洋史'], {'practice': [2, 2]})
            finally:
                db.close()
