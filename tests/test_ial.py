import json, sys, sqlite3, tempfile, unittest
from datetime import date, timedelta
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "skills/ial-skill/scripts"))
import ial

class TestIAL(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.db = ial.connect(self.home)
        self.addCleanup(self.db.close)
        self.day = date(2026,1,1)
        self.lesson = json.loads((root / "examples/demo.json").read_text("utf8"))

    def submit(self, uid, mode, answers, day=0):
        self.db.execute("INSERT INTO quizzes VALUES (?,?)",
                        (uid,json.dumps(dict(self.lesson,mode=mode))))
        return ial.grade(self.db,dict(id=uid,answers=answers),self.day+timedelta(days=day))

    def test_score(self):
        self.assertEqual(self.submit("a","formal",[[0,"high"],[0,"guess"]])["score"],1)
        self.submit("b","repair",[[1,None],[0,None]])
        r = ial.report(self.db,self.day)
        self.assertEqual(r["scores"]["網路"],{"formal":[1,2],"repair":[2,2]})
        self.assertEqual(r["plan"][0]["action"],"contrast")
        with self.assertRaises(sqlite3.IntegrityError):
            ial.grade(self.db,dict(id="a",answers=[[1,None],[0,None]]),self.day)

    def test_schedule(self):
        for j,mode in enumerate(["formal","delayed"]):
            self.submit(str(j),mode,[[1,"high"],[-1,None]],j)
        plan=ial.report(self.db,self.day+timedelta(days=2))["plan"]
        self.assertTrue(plan[0]["ready"])
        self.assertEqual(plan[1]["due"],"2026-01-05")

    def test_reject(self):
        with self.assertRaises(ValueError):
            self.submit("c","practice",[[0,None]])
        self.assertFalse(ial.report(self.db,self.day)["plan"])

    def test_render(self):
        self.lesson["items"][0]["prompt"]="</script><script>alert(1)"
        out=self.home/"lesson.html"
        ial.render(self.lesson,out)
        self.assertEqual(out.read_text("utf8").count("</script>"),1)

    def test_cross_domain(self):
        for method in ("simulation", "example"):
            for i in range(5):
                uid = method + str(i)
                self.lesson.update(domain=uid, method=method)
                self.submit(uid, "formal", [[1,None],[0,None]])
                picks = [[1,None],[0,None]] if method == "example" else [[0,None],[1,None]]
                self.submit(uid+"d", "delayed", picks, 1)
                self.submit(uid+"again", "delayed", picks, 1)
        result = ial.report(self.db, self.day + timedelta(days=1))
        self.assertEqual(len(result["scores"]), 10)
        self.assertEqual(result["method_evidence"]["example"], [10,10])
        self.assertEqual(result["trial_method"], "example")

    def test_early_review(self):
        for j,mode in enumerate(["formal","delayed","delayed"]):
            self.submit(str(j),mode,[[1,"high"],[0,None]],j)
        result=ial.report(self.db,self.day+timedelta(days=2))
        self.assertEqual(result["plan"][0]["due"],"2026-01-05")
        self.assertIsNone(result["trial_method"])

    def test_recall(self):
        self.lesson = json.loads((root / "examples/recall.json").read_text("utf8"))
        ial.validate(self.lesson)
        self.submit("a","formal",[[" are ","high"],[1,"high"]])
        self.submit("b","delayed",[[-1,None],[0,None]],1)
        self.submit("c","delayed",[["is","high"],[0,None]],7)
        result=ial.report(self.db,self.day+timedelta(days=7))
        self.assertEqual(result["scores"]["英文"]["formal"],[1,2])
        self.assertEqual(result["by_task"][1]["high_errors"],1)
        self.assertEqual([(r["days"],r["kind"],r["hits"]) for r in result["cross_day"]],
                         [(1,"recall",0),(1,"choice",1),(7,"recall",0),(7,"choice",1)])

    def test_recall_validation(self):
        self.lesson = json.loads((root / "examples/recall.json").read_text("utf8"))
        for i,invalid in enumerate(["  ",None,False,-1.0,1]):
            with self.assertRaises(ValueError):
                self.submit(str(i),"formal",[[invalid,None],[0,None]])
        self.lesson["items"][0]["key"]=0
        with self.assertRaises(ValueError):
            ial.validate(self.lesson)
