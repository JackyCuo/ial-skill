"""規則文字的一致性：A11、A16、D2、D5、D6。只查會互相矛盾的地方，不管用字。"""
import json
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/ial-skill/scripts'))
import ial

SKILL = (ROOT / 'skills/ial-skill/SKILL.md').read_text('utf8')
PROMPT = (ROOT / 'skills/ial-skill/references/universal-prompt.md').read_text('utf8')
DOCS = [p for p in ROOT.rglob('*') if p.suffix in ('.md', '.yaml', '.html') and '.git' not in p.parts]


class RuleTests(unittest.TestCase):
    def test_a11_modes_map_to_engine(self):
        named = set(re.findall(r'^\| [^|]+ \| `(\w+)` \|', PROMPT, re.M))
        table = dict(re.findall(r'^\| (\w+) \| (not registered|\w+)', SKILL, re.M))
        self.assertEqual(named, set(table))
        self.assertEqual(set(table.values()) - {'not registered'}, set(ial.MODES))
        self.assertEqual((table['prediction'], table['same_day']), ('not registered', 'practice'))

    def test_a16_novices_see_an_example_first(self):
        rule = next(line for line in SKILL.splitlines() if '直覺修正' in line and 'new concept' in line)
        self.assertRegex(rule, r'no prior knowledge.*worked example first')

    def test_d2_handoff_states_its_range(self):
        handoff = json.loads(re.search(r'```json\n(.*?)```', PROMPT, re.S)[1])
        self.assertEqual(handoff['protocol'], 'ial-handoff/1')
        self.assertLessEqual({'scope', 'from', 'to'}, set(handoff))
        for scope in ('recent', 'full'):
            self.assertIn(f'`{scope}`', PROMPT)

    def test_d5_versions_live_in_changelog(self):
        for path in DOCS:
            if path.name != 'CHANGELOG.md':
                with self.subTest(path=path.relative_to(ROOT)):
                    self.assertNotRegex(path.read_text('utf8'), r'\bv?0\.\d+\.\d+\b|skill_version')

    def test_d6_full_flow_has_one_home(self):
        # 修正句型是完整流程的核心步驟，只該出現在通用 Prompt。
        homes = [p.name for p in DOCS if re.search(r'我原(本)?以為＿', p.read_text('utf8'))]
        self.assertEqual(homes, ['universal-prompt.md'])
        for name in ('README.md', 'skills/ial-skill/references/teaching.md'):
            self.assertIn('universal-prompt.md#直覺修正', (ROOT / name).read_text('utf8'))

    def test_skill_is_not_tied_to_one_agent(self):
        folder = ROOT / 'skills/ial-skill'
        meta = re.match(r'---\nname: (\S+)\ndescription: "(.+)"\n---\n', SKILL)
        self.assertEqual(meta[1], folder.name)  # agentskills.io 規格
        self.assertRegex(meta[1], r'^[a-z0-9]+(-[a-z0-9]+)*$')
        self.assertLessEqual(len(meta[2]), 1024)
        for path in folder.rglob('*'):  # agents/openai.yaml 是 Codex 的選配檔，其他 agent 會略過
            if path.suffix in ('.md', '.html', '.py'):
                with self.subTest(path=path.name):
                    self.assertNotRegex(path.read_text('utf8'), r'Codex|\$ial-skill')
        self.assertRegex(SKILL, r'do not persist.*ial-handoff/1')

    def test_gui_comes_before_text(self):
        gui = SKILL.split('## Call the GUI')[1].split('\n## ')[0]
        order = [gui.index(k) for k in ('native question', 'renders inline', 'local HTML file', 'Plain text')]
        self.assertEqual(order, sorted(order))
        self.assertLess(SKILL.index('## Call the GUI'), SKILL.index('## Teach'))
        block = re.search(r'copyable text block[^.]*', gui)[0]
        for part in ('prediction', 'reason', 'actions', 'revised rule', 'confidence'):
            self.assertIn(part, block)
        section = PROMPT.split('## 4.')[1].split('## 5.')[0]
        for part in ('預測', '理由', '操作', '修正後的規則', '信心'):
            self.assertIn(part, re.search(r'可複製的結果文字[^。]*', section)[0])

    def test_shortest_lesson_is_the_same_everywhere(self):
        skill = SKILL.split('## Shortest complete lesson')[1].split('\n## ')[0]
        prompt = PROMPT.split('## 3.')[1].split('\n## ')[0]
        self.assertEqual(re.findall(r'^\d\. ([\w -]+):', skill, re.M),
                         ['Attempt', 'Feedback', 'Unaided check', 'Wrap-up'])
        self.assertEqual(re.findall(r'^\d\. \*\*(\w+)\*\*', prompt, re.M),
                         ['先試', '回饋', '獨立驗收', '結算'])
        self.assertLess(SKILL.index('## Shortest complete lesson'), SKILL.index('## Teach'))
        for text, keep, untested, direct in ((skill, 'keep steps 3 and 4', 'not verified', 'direct answer'),
                                             (prompt, '不能省略獨立驗收和結算', '尚未驗證', '直接解答')):
            for phrase in (keep, untested, direct, '15'):
                self.assertIn(phrase, text)

    def test_exam_rule_matches_engine(self):
        self.assertEqual(ial.EXAM_BUFFER, 3)
        self.assertRegex(SKILL, r'ial\.py exam .*three days before')
        for text in (PROMPT, *((ROOT / p).read_text('utf8') for p in ('README.md', 'docs/05-diagrams.md'))):
            self.assertIn('提前到考前 3 天', text)
        self.assertIn('three days before', (ROOT / 'README.en.md').read_text('utf8'))
        self.assertIn('exam_date', json.loads(re.search(r'```json\n(.*?)```', PROMPT, re.S)[1]))

    def test_learner_locates_the_error_first(self):
        core = PROMPT.split('## 核心理念')[1].split('\n## ')[0]
        steps = re.findall(r'^\d\. \*\*(\w+)\*\*', core, re.M)
        self.assertEqual(steps, ['定位', '查證', '修正', '驗證'])
        self.assertIn('不要先公布正解', core)
        self.assertRegex(PROMPT.split('## 3.')[1], r'答錯先照「知道自己錯在哪裡」')
        self.assertRegex(SKILL, r'- scaffold:.*look for the error first')
        self.assertRegex(SKILL, r'locate the first unsupported step before you reveal')
        locate = re.search(r'^1\. \*\*定位.*', core, re.M)[0]
        for text, ask, hidden, options in (
                (SKILL, 'Which step do you want to recheck?', r'Do not name or hint at the location in the question, its title or its options', "can't find it"),
                (locate, '你最想重新檢查哪一步？', r'不點名位置：題目、標題和選項都不能暗示', '找不到')):
            self.assertIn(ask, text)
            self.assertRegex(text, hidden)
            self.assertIn(options, text)
        for text in (SKILL, core):  # 要求直接解答、一開始就不會，都不能硬問
            self.assertRegex(text, r'direct answers|直接解答')
            self.assertRegex(text, r'no step to locate|沒有錯步可找')

    def test_readmes_match(self):
        def shape(name):
            text = (ROOT / name).read_text('utf8')
            links = {x for x in re.findall(r'\]\(([^)]+)\)', text) if not x.startswith('README')}
            commands = re.findall(r'^(?:python3|node|cd) .*?(?= "|$)', text, re.M)
            return links, commands, len(re.findall(r'^##+ ', text, re.M)), text.count('\n|')
        self.assertEqual(shape('README.md'), shape('README.en.md'))

    def test_links_resolve(self):
        def anchors(text):
            heads = {re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-')
                     for h in re.findall(r'^#+ (.+)$', text, re.M)}
            return heads | set(re.findall(r'<a id="([^"]+)"', text))
        for path in (p for p in DOCS if p.suffix == '.md'):
            for link in re.findall(r'\]\((?!https?:)([^)]+)\)', path.read_text('utf8')):
                with self.subTest(path=path.name, link=link):
                    name, _, anchor = unquote(link).partition('#')
                    target = (path.parent / name).resolve() if name else path
                    self.assertTrue(target.exists())
                    if anchor:
                        self.assertIn(anchor, anchors(target.read_text('utf8')))


if __name__ == '__main__':
    unittest.main()
