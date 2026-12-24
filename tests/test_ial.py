import json, subprocess, sys, sqlite3, tempfile, unittest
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

    def test_page_language(self):
        for lang in ("zh-Hant","en"):
            ial.validate(dict(self.lesson,lang=lang))
        ial.validate(self.lesson)  # 沒寫就是中文
        for lang in ("EN","ja",1,["en"]):
            with self.subTest(lang=lang), self.assertRaises(ValueError):
                ial.validate(dict(self.lesson,lang=lang))
        out=self.home/"en.html"
        ial.render(dict(self.lesson,lang="en"),out)
        self.assertIn('"lang": "en"',out.read_text("utf8"))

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
        self.assertNotIn("trial_method", result)

    def test_early_review(self):
        for j,mode in enumerate(["formal","delayed","delayed"]):
            self.submit(str(j),mode,[[1,"high"],[0,None]],j)
        result=ial.report(self.db,self.day+timedelta(days=2))
        self.assertEqual(result["plan"][0]["due"],"2026-01-05")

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

    # 報告 2026-12-24 的六項嚴重問題，編號對應報告。
    def one(self, uid, mode, answer, day=0, recall=False):
        """登記一題，概念固定為 c。"""
        q = dict(concept="c", prompt="p", why="w")
        q.update(dict(accept=["a"]) if recall else dict(choices=["a","b","x"], key=0))
        self.lesson = dict(domain="D", items=[q])
        return self.submit(uid, mode, [answer], day)

    def plan(self, day):
        return {s["kind"]: s for s in ial.report(self.db, self.day+timedelta(days=day))["plan"]}

    def test_a1_choice_does_not_cover_recall_failure(self):
        self.one("a","formal",["a","high"],0,recall=True)
        self.one("b","delayed",[-1,None],1,recall=True)
        self.one("c","formal",[0,"high"],1)
        self.one("d","delayed",[0,"high"],2)
        plan = self.plan(2)
        self.assertEqual((plan["recall"]["streak"],plan["recall"]["action"],plan["recall"]["due"]),
                         (0,"scaffold","2026-01-03"))
        self.assertTrue(plan["recall"]["ready"])
        self.assertEqual(plan["choice"]["due"],"2026-01-06")

    def test_a1_choice_alone_never_reaches_transfer(self):
        self.one("a","formal",[0,"high"],0)
        for d in (1,4,11,25):
            self.one(str(d),"delayed",[0,"high"],d)
        self.assertEqual(self.plan(25)["choice"]["action"],"recall")
        self.one("r","formal",["a","high"],0,recall=True)
        self.one("s","delayed",["a","high"],1,recall=True)
        self.assertEqual(self.plan(25)["recall"]["action"],"transfer")

    def test_a2_short_answers_come_first(self):
        lesson = json.loads((root / "examples/recall.json").read_text("utf8"))
        lesson["items"].reverse()
        quiz = ial.render(lesson, self.home/"q.html")
        self.assertEqual(["accept" in q for q in quiz["items"]],[True,False])
        self.assertIn(json.dumps(quiz["items"],ensure_ascii=False),(self.home/"q.html").read_text("utf8"))

    def test_a3_practice_errors_pull_review_in(self):
        for mode in ("practice","repair"):
            with self.subTest(mode=mode):
                self.db.execute("DELETE FROM attempts"); self.db.execute("DELETE FROM quizzes")
                self.one("a","formal",[0,"high"],0)
                self.one("b","delayed",[0,"high"],1)
                self.one("c",mode,[0,"high"],2)
                self.assertEqual(self.plan(2)["choice"]["due"],"2026-01-05")  # 答對不延後也不提前
                self.one("d",mode,[1,"high"],2)
                got = self.plan(2)["choice"]
                self.assertEqual((got["streak"],got["action"],got["due"]),(0,"contrast","2026-01-04"))
                self.one("e",mode,[0,"high"],2)
                self.assertEqual(self.plan(2)["choice"],got)  # 修復答對不會抹掉錯誤

    def event(self, **k):
        return dict(dict(id="essay-1",domain="西洋史",mode="formal",concept="史論",task="短論點",
                         earned=5,possible=6,pass_mark=4,hint_used=False,confidence="high"),**k)

    def test_a4_open_work_is_scheduled(self):
        ial.record(self.db,self.event(),self.day)
        self.assertEqual(self.plan(0)["open"]["due"],"2026-01-02")
        ial.record(self.db,self.event(id="essay-2",mode="delayed"),self.day+timedelta(days=1))
        self.assertEqual((self.plan(1)["open"]["due"],self.plan(1)["open"]["action"]),("2026-01-05","transfer"))
        # 靠提示才過關，不能延長間隔。
        ial.record(self.db,self.event(id="essay-3",mode="delayed",hint_used=True),self.day+timedelta(days=4))
        self.assertEqual((self.plan(4)["open"]["due"],self.plan(4)["open"]["action"]),("2026-01-06","recall"))
        ial.record(self.db,self.event(id="essay-4",mode="delayed",earned=3),self.day+timedelta(days=5))
        self.assertEqual(self.plan(5)["open"]["action"],"contrast")
        task = next(t for t in ial.report(self.db,self.day)["by_task"] if t["mode"]=="delayed")
        self.assertEqual((task["kind"],task["hits"],task["n"],task["earned"],task["possible"]),("open",2,3,13,18))

    def test_a4_rejects_bad_events(self):
        for bad in (dict(earned=7),dict(earned=-1),dict(earned=True),dict(possible=0),dict(pass_mark=0),
                    dict(pass_mark=7),dict(possible=float("inf")),dict(earned=float("nan")),dict(hint_used=None),
                    dict(mode="x"),dict(concept=" "),dict(id=""),dict(confidence="maybe"),dict(method="x")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ial.record(self.db,self.event(**bad),self.day)
        with self.assertRaises(ValueError):
            ial.record(self.db,[],self.day)
        ial.record(self.db,self.event(),self.day)
        with self.assertRaises(sqlite3.IntegrityError):
            ial.record(self.db,self.event(earned=0),self.day)
        with self.assertRaises(ValueError):  # 人工事件不能走 grade
            ial.grade(self.db,dict(id="essay-1",answers=[[6,None]]),self.day)
        self.assertEqual(ial.report(self.db,self.day)["scores"],{"西洋史":{"formal":[1,1]}})
        self.lesson["items"][0]["pass_mark"] = 1
        with self.assertRaises(ValueError):  # 測驗題不能冒充開放題
            ial.validate(self.lesson)

    def test_a5_no_automatic_method_recommendation(self):
        for method, wrong in (("contrast",0),("example",5)):
            q = [dict(concept=method+str(i),prompt="p",why="w",choices=["a","b"],key=0) for i in range(5)]
            self.lesson = dict(domain="D",method=method,items=q)
            self.submit(method,"formal",[[0,None]]*5)
            self.submit(method+"d","delayed",[[int(i<wrong),None] for i in range(5)],1)
        result = ial.report(self.db,self.day+timedelta(days=1))
        self.assertEqual(result["method_evidence"],{"contrast":[5,5],"example":[0,5]})
        self.assertNotIn("trial_method",result)

    def test_b1_void_item_and_quiz(self):
        self.submit("a","formal",[[0,"high"],[0,"high"]])
        ial.void(self.db,"a",1,"答案設錯",self.day)
        result = ial.report(self.db,self.day)
        self.assertEqual(result["scores"],{"網路":{"formal":[1,1]}})
        self.assertEqual([s["concept"] for s in result["plan"]],["MAC 轉送"])
        self.assertEqual(ial.void(self.db,"a",None,"整份作廢",self.day)["voided"],[1,2])
        result = ial.report(self.db,self.day)
        self.assertEqual((result["scores"],result["plan"],result["by_task"]),({},[],[]))
        # 原紀錄留著，第一次寫的原因不會被蓋掉。
        self.assertEqual(self.db.execute("SELECT count(*) FROM attempts").fetchone()[0],1)
        self.assertEqual([r[0] for r in self.db.execute("SELECT reason FROM voids ORDER BY item")],["答案設錯","整份作廢"])
        for uid,item,reason in (("no",None,"x"),("a",0,"x"),("a",3,"x"),("a",1," ")):
            with self.assertRaises(ValueError):
                ial.void(self.db,uid,item,reason,self.day)

    def test_b1_void_restores_earlier_schedule(self):
        self.one("a","formal",[0,"high"],0)
        self.one("b","delayed",[0,"high"],1)
        before = self.plan(4)
        self.one("bad","delayed",[1,"high"],4)
        self.assertNotEqual(self.plan(4),before)
        ial.void(self.db,"bad",None,"題目有歧義",self.day)
        self.assertEqual(self.plan(4),before)

    def test_cli(self):
        def run(*args):
            return subprocess.run([sys.executable,ial.__file__,"--home",str(self.home/"cli"),*map(str,args)],
                                  capture_output=True,text=True,encoding="utf8")
        event = self.home/"event.json"
        event.write_text(json.dumps(self.event()),"utf8")
        self.assertEqual(json.loads(run("record",event).stdout)["passed"],True)
        self.assertIn("Already graded",run("record",event).stderr)
        self.assertEqual(json.loads(run("plan").stdout)["plan"][0]["kind"],"open")
        self.assertNotEqual(run("void","essay-1").returncode,0)  # 一定要寫原因
        self.assertEqual(json.loads(run("void","essay-1","--item","1","--reason","評分錯誤").stdout)["voided"],[1])
        self.assertEqual(json.loads(run("plan").stdout)["plan"],[])

    def test_old_database_still_opens(self):
        home = self.home/"old"; home.mkdir()
        db = sqlite3.connect(home/"study.db")
        db.executescript("CREATE TABLE quizzes(id TEXT PRIMARY KEY, body TEXT NOT NULL);"
                         "CREATE TABLE attempts(id TEXT PRIMARY KEY, day TEXT NOT NULL, answers TEXT NOT NULL);")
        db.execute("INSERT INTO quizzes VALUES (?,?)",("a",json.dumps(dict(self.lesson,mode="formal"))))
        db.execute("INSERT INTO attempts VALUES ('a','2026-01-01','[[1,null],[0,null]]')")
        db.commit(); db.close()
        db = ial.connect(home); self.addCleanup(db.close)
        self.assertEqual(ial.report(db,self.day)["scores"],{"網路":{"formal":[2,2]}})

    # 測驗頁問題 A7、A9、B4、B7、B8。A9 與 B8 在 tests/quiz.cjs。
    def climb(self):
        """一路有把握答對，第 25 天升到 30 天間隔，下次到期是第 55 天。"""
        self.one("a","formal",[0,"high"],0)
        for d in (1,4,11,25):
            self.one(str(d),"delayed",[0,"high"],d)
        self.assertEqual((self.plan(25)["choice"]["streak"],self.plan(25)["choice"]["due"]),(4,"2026-02-25"))

    def test_a7_unsure_success_steps_back_once(self):
        self.climb()
        self.one("low","delayed",[0,"low"],55)
        got = self.plan(55)["choice"]
        self.assertEqual((got["streak"],got["action"],got["due"]),(3,"recall","2026-03-11"))

    def test_a7_guess_still_restarts(self):
        self.climb()
        self.one("g","delayed",[0,"guess"],55)
        self.assertEqual((self.plan(55)["choice"]["streak"],self.plan(55)["choice"]["due"]),(0,"2026-02-26"))

    def test_a7_unsure_never_postpones(self):
        self.climb()
        self.one("early","formal",[0,"low"],54)  # 退一級是 14 天，但原本明天就到期
        self.assertEqual((self.plan(54)["choice"]["streak"],self.plan(54)["choice"]["due"]),(3,"2026-02-25"))
        self.one("late","formal",[0,"low"],60)  # 已到期只有 delayed 能消掉
        self.assertEqual((self.plan(60)["choice"]["streak"],self.plan(60)["choice"]["due"]),(3,"2026-02-25"))
        self.one("check","delayed",[0,"low"],60)
        self.assertEqual((self.plan(60)["choice"]["streak"],self.plan(60)["choice"]["due"]),(2,"2026-03-09"))

    def respond(self, uid, answers, when=None, today=0):
        self.db.execute("INSERT INTO quizzes VALUES (?,?)",(uid,json.dumps(dict(self.lesson,mode="formal"))))
        extra = {} if when is None else dict(submitted_at=when)
        return ial.grade(self.db,dict(id=uid,answers=answers,**extra),self.day+timedelta(days=today))

    def test_a7_new_pages_must_report_confidence(self):
        stamp = "2026-01-01T09:00:00+08:00"
        with self.assertRaises(ValueError):
            self.respond("a",[[1,None],[0,"high"]],stamp)
        self.assertEqual(self.respond("b",[[1,"low"],[-1,None]],stamp)["score"],1)
        self.assertEqual(self.respond("old",[[1,None],[0,None]])["score"],2)  # 舊版作答檔照收

    def test_b4_uses_answer_day(self):
        ok = [[1,"high"],[0,"high"]]
        # 台灣 1 月 5 日清晨仍是 UTC 的 1 月 4 日，要記學習者當地日期。
        self.assertEqual(self.respond("a",ok,"2026-01-05T00:30:00+08:00",today=6)["day"],"2026-01-05")
        self.assertEqual(ial.report(self.db,self.day)["plan"][0]["due"],"2026-01-06")
        self.assertEqual(self.respond("b",ok,today=6)["day"],"2026-01-07")  # 沒有時間就用匯入日
        self.assertEqual(self.respond("c",ok,"2031-01-01T00:00:00+08:00",today=6)["day"],"2026-01-07")
        for i,bad in enumerate(("昨天","",5,[])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.respond("bad%d"%i,ok,bad)

    def test_b4_late_import_is_replayed_in_order(self):
        self.one("wed","delayed",[0,"high"],2)
        self.db.execute("INSERT INTO quizzes VALUES (?,?)",("mon",json.dumps(dict(self.lesson,mode="formal"))))
        ial.grade(self.db,dict(id="mon",answers=[[0,"high"]],submitted_at="2026-01-01T20:00:00+08:00"),
                  self.day+timedelta(days=3))
        self.assertEqual([(c["days"],c["hits"]) for c in ial.report(self.db,self.day)["cross_day"]],[(2,1)])

    def test_b7_full_width_input(self):
        def ok(accept, pick):
            return ial.is_correct(dict(accept=accept),pick)
        for accept,pick in ((["5"],"５"),(["16/25"],"１６／２５"),(["TLS"],"ＴＬＳ"),(["a b"],"a　b"),(["５"],"5"),(["5"],"　5 ")):
            with self.subTest(pick=pick):
                self.assertTrue(ok(accept,pick))
        for accept,pick in ((["TLS"],"tls"),(["10²"],"102"),(["5"],"5 bytes")):
            with self.subTest(pick=pick):
                self.assertFalse(ok(accept,pick))

    def test_a14_first_confident_success(self):
        self.one("r","formal",["a","high"],0,recall=True)
        self.one("c","formal",[0,"high"],0)
        ial.record(self.db,self.event(domain="D",concept="c"),self.day)
        self.assertEqual({k:s["action"] for k,s in self.plan(0).items()},
                         {"recall":"transfer","choice":"recall","open":"transfer"})
        self.assertEqual({s["due"] for s in self.plan(0).values()},{"2026-01-02"})  # 仍是隔天驗證
        self.one("low","formal",["a","low"],0,recall=True)
        self.assertEqual(self.plan(0)["recall"]["action"],"recall")

    # 考試日期：第 0 天是 2026-01-01。
    def exam(self, day, today=0):
        return ial.set_exam(self.db,"D",day,self.day+timedelta(days=today))

    def test_exam_pulls_reviews_before_it(self):
        self.climb()                                   # 第 25 天測完，原本第 55 天才複習
        self.assertEqual(self.exam("2026-02-10",25)["plan"][0]["due"],"2026-02-07")
        plan = self.plan(37)["choice"]                 # 第 37 天是 2/7
        self.assertEqual((plan["ready"],plan["exam"]),(True,"2026-02-10"))
        self.assertNotIn("full",plan)
        self.assertFalse(self.plan(36)["choice"]["ready"])

    def test_exam_leaves_earlier_reviews_alone(self):
        self.one("a","formal",[0,"high"],0)
        for exam in ("2026-01-03","2026-03-01"):       # 隔天到期，本來就在考前
            with self.subTest(exam=exam):
                self.assertEqual(self.exam(exam)["plan"][0]["due"],"2026-01-02")

    def test_exam_check_settles_without_raising_streak(self):
        self.one("a","formal",[0,"high"],0)
        for d in (1,4):
            self.one(str(d),"delayed",[0,"high"],d)    # 升到 7 天間隔，原本第 11 天到期
        self.exam("2026-01-11",4)
        self.assertEqual(self.plan(4)["choice"]["due"],"2026-01-08")
        self.one("early","delayed",[0,"high"],7)       # 只隔 3 天，不能當成通過 7 天
        plan = self.plan(7)["choice"]
        self.assertEqual((plan["streak"],plan["due"],plan["ready"]),(2,"2026-01-15",False))

    def test_exam_errors_are_repaired_before_it(self):
        self.climb()
        self.exam("2026-02-10",25)
        self.one("pre","delayed",[1,"high"],37)
        self.assertEqual(self.plan(37)["choice"]["due"],"2026-02-08")

    def test_exam_over_restores_interval(self):
        self.climb()
        self.exam("2026-02-10",25)
        plan = self.plan(40)["choice"]                 # 考試當天，考前沒複習到
        self.assertEqual((plan["due"],plan["ready"]),("2026-02-25",False))
        self.assertNotIn("exam",plan)
        self.one("after","delayed",[0,"high"],41)      # 考後太早測，照舊不延後
        self.assertEqual(self.plan(41)["choice"]["due"],"2026-02-25")

    def test_exam_is_per_domain_and_replaceable(self):
        self.climb()
        ial.set_exam(self.db,"別科","2026-02-10",self.day)
        self.assertEqual(self.plan(25)["choice"]["due"],"2026-02-25")
        self.exam("2026-02-10",25); self.exam("2026-02-20",25)
        self.assertEqual(self.plan(25)["choice"]["due"],"2026-02-17")
        self.assertEqual(self.exam(None,25)["plan"][0]["due"],"2026-02-25")
        self.exam("2026-02-20",25)
        for bad in ("2026-01-26","2026-01-01","下週"):   # 今天、過去、看不懂的日期
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.exam(bad,25)
        self.assertEqual(self.plan(25)["choice"]["due"],"2026-02-17")  # 輸入錯誤不影響原設定

    def test_exam_cli(self):
        def run(*args):
            out = subprocess.run([sys.executable,ial.__file__,"--home",str(self.home/"x"),*args],
                                 capture_output=True,text=True,encoding="utf8")
            return out.returncode, out.stdout and json.loads(out.stdout), out.stderr
        later = (date.today()+timedelta(days=30)).isoformat()
        self.assertEqual(run("exam","英文",later)[1],{"domain":"英文","exam":later,"plan":[]})
        self.assertIsNone(run("exam","英文")[1]["exam"])
        code, _, err = run("exam","英文","2020-01-01")
        self.assertEqual((code,err.strip()),(1,"The exam date must be after today"))
