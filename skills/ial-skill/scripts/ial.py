"""Local quiz renderer and append-only study log. Python 3.10+."""
import argparse
import json
import os
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
from uuid import uuid4

MODES = ('practice', 'formal', 'repair', 'delayed')
METHODS = (None, 'contrast', 'simulation', 'example')
CONFIDENCE = (None, 'high', 'low', 'guess')
LANGS = (None, 'zh-Hant', 'en')  # Quiz page buttons. None keeps Chinese.
EXAM_BUFFER = 3  # Days kept before an exam to spread the last reviews and repair errors.
# Full-width forms only. NFKC would also turn 10² into 102. Keep in step with plain() in quiz.html.
HALF_WIDTH = {c: c - 0xFEE0 for c in range(0xFF01, 0xFF5F)} | {0x3000: ' '}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(s):
    return isinstance(s, str) and bool(s.strip())


def plain(s):
    return s.translate(HALF_WIDTH).strip()


def kind_of(q):
    return 'recall' if 'accept' in q else 'open' if 'pass_mark' in q else 'choice'


def is_correct(q, pick):
    if 'pass_mark' in q:
        return pick >= q['pass_mark']
    if 'accept' in q:
        return isinstance(pick, str) and plain(pick) in map(plain, q['accept'])
    return pick == q['key']


def validate(lesson):
    require(isinstance(lesson, dict) and label(lesson.get('domain')), 'Missing domain')
    require(lesson.get('mode') in MODES, 'Unknown mode')
    require(lesson.get('method') in METHODS, 'Unsupported teaching method')
    require(lesson.get('lang') in LANGS, 'lang must be zh-Hant or en')
    items = lesson.get('items')
    require(isinstance(items, list) and items, 'Empty quiz')
    for q in items:
        require(isinstance(q, dict) and all(label(q.get(k)) for k in
                ('concept', 'prompt', 'why')), 'Missing concept, prompt or why')
        require('pass_mark' not in q, 'Open work is registered with record')
        if 'accept' in q:
            accepted = q['accept']
            require('choices' not in q and 'key' not in q and isinstance(accepted, list)
                    and accepted and all(label(x) and x == x.strip() for x in accepted),
                    'Recall needs an explicit list of accepted strings')
            continue
        choices = q.get('choices')
        require(isinstance(choices, list) and 2 <= len(choices) <= 6
                and all(map(label, choices)) and len(set(x.strip() for x in choices))
                == len(choices), 'Need 2–6 distinct choices')
        require(type(q.get('key')) is int and 0 <= q['key'] < len(choices), 'Bad key')


def render(lesson, out):
    validate(lesson)
    # Short answers first, so no choice question can show their answers.
    items = sorted(lesson['items'], key=lambda q: 'accept' not in q)
    quiz = dict(lesson, id=uuid4().hex, items=items)
    template = (Path(__file__).resolve().parents[1] / 'assets/quiz.html').read_text('utf8')
    data = json.dumps(quiz, ensure_ascii=False).replace('<', r'\u003c')
    with out.open('x', encoding='utf8') as f:
        f.write(template.replace('/*DATA*/', data))
    return quiz


def connect(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(root / 'study.db')
    db.executescript("""
        CREATE TABLE IF NOT EXISTS quizzes(id TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts(
            id TEXT PRIMARY KEY, day TEXT NOT NULL, answers TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS voids(
            id TEXT NOT NULL, item INTEGER NOT NULL, day TEXT NOT NULL, reason TEXT NOT NULL,
            PRIMARY KEY(id, item));
        CREATE TABLE IF NOT EXISTS exams(domain TEXT PRIMARY KEY, day TEXT NOT NULL);
    """)
    return db


def grade(db, response, today):
    require(isinstance(response, dict) and label(response.get('id')), 'Missing quiz ID')
    uid = response['id']
    row = db.execute('SELECT body FROM quizzes WHERE id=?', (uid,)).fetchone()
    require(row, 'Unknown quiz ID. Use the original study directory.')
    quiz = json.loads(row[0])
    require(not any('pass_mark' in q for q in quiz['items']), 'Open work is registered with record')
    answers = response.get('answers')
    require(isinstance(answers, list) and len(answers) == len(quiz['items']), 'Incomplete quiz')
    day, stamp = today, response.get('submitted_at')
    if 'submitted_at' in response:  # Older pages sent no time or required confidence.
        require(label(stamp), 'Invalid submitted_at')
        # The learner's own calendar day. A clock running ahead falls back to today.
        day = min(datetime.fromisoformat(stamp).date(), today)
    results = []
    for q, pair in zip(quiz['items'], answers):
        require(isinstance(pair, list) and len(pair) == 2, 'Malformed answer')
        pick, confidence = pair
        if 'accept' in q:
            require(label(pick) or (type(pick) is int and pick == -1), 'Invalid recall')
        else:
            require(type(pick) is int and -1 <= pick < len(q['choices']), 'Invalid selection')
        require(confidence in CONFIDENCE, 'Invalid confidence')
        require(confidence or pick == -1 or not stamp, 'Missing confidence')
        results.append(is_correct(q, pick))
    with db:
        db.execute('INSERT INTO attempts VALUES (?,?,?)',
                   (uid, day.isoformat(), json.dumps(answers)))
    return {'id': uid, 'day': day.isoformat(), 'mode': quiz['mode'], 'score': sum(results), 'total': len(results), 'correct': results}


def record(db, event, today):
    """Register one human-graded task, so open work is scheduled too."""
    require(isinstance(event, dict) and all(label(event.get(k)) for k in
            ('id', 'domain', 'concept', 'task')), 'Missing id, domain, concept or task')
    require(event.get('mode') in MODES, 'Unknown mode')
    require(event.get('method') in METHODS, 'Unsupported teaching method')
    require(event.get('confidence') in CONFIDENCE, 'Invalid confidence')
    require(type(event.get('hint_used')) is bool, 'hint_used must be true or false')
    earned, possible, pass_mark = (event.get(k) for k in ('earned', 'possible', 'pass_mark'))
    require(all(type(x) in (int, float) for x in (earned, possible, pass_mark))
            and 0 <= earned <= possible < float('inf') and 0 < pass_mark <= possible,
            'Need 0 <= earned <= possible and 0 < pass_mark <= possible')
    item = dict(concept=event['concept'], prompt=event['task'], possible=possible,
                pass_mark=pass_mark, hint_used=event['hint_used'])
    quiz = dict(id=event['id'], domain=event['domain'], mode=event['mode'],
                method=event.get('method'), items=[item])
    with db:
        db.execute('INSERT INTO quizzes VALUES (?,?)', (quiz['id'], json.dumps(quiz)))
        db.execute('INSERT INTO attempts VALUES (?,?,?)', (
            quiz['id'], today.isoformat(), json.dumps([[earned, event.get('confidence')]])))
    return {'id': quiz['id'], 'mode': quiz['mode'], 'earned': earned, 'possible': possible,
            'passed': is_correct(item, earned)}


def void(db, uid, number, reason, today):
    """Exclude a flawed question (1-based) or a whole quiz. The attempt itself is kept."""
    row = db.execute('SELECT body FROM quizzes WHERE id=?', (uid,)).fetchone()
    require(row, 'Unknown quiz ID. Use the original study directory.')
    require(label(reason), 'Missing reason')
    count = len(json.loads(row[0])['items'])
    require(number is None or 1 <= number <= count, f'Item must be 1 to {count}')
    numbers = list(range(1, count + 1)) if number is None else [number]
    with db:
        db.executemany('INSERT OR IGNORE INTO voids VALUES (?,?,?,?)',
                       [(uid, n, today.isoformat(), reason) for n in numbers])
    return {'id': uid, 'voided': numbers}


def set_exam(db, domain, day, today):
    """Keep one exam date per domain. No date removes it."""
    require(label(domain), 'Missing domain')
    if day:
        day = date.fromisoformat(day)
        require(day > today, 'The exam date must be after today')
    with db:
        db.execute('DELETE FROM exams WHERE domain=?', (domain,))
        if day:
            db.execute('INSERT INTO exams VALUES (?,?)', (domain, day.isoformat()))
    # An empty plan here can mean that the domain is spelled differently in the log.
    return {'domain': domain, 'exam': day and day.isoformat(),
            'plan': [s for s in report(db, today)['plan'] if s['domain'] == domain]}


def report(db, today):
    totals, memory, taught, evidence = {}, {}, {}, {}
    breakdown, lessons, checks = {}, {}, {}
    voided = set(db.execute('SELECT id, item FROM voids'))
    exams = dict(db.execute('SELECT domain, day FROM exams'))
    rows = db.execute("""SELECT attempts.id, day, body, answers FROM attempts JOIN quizzes USING(id)
                         ORDER BY day, attempts.rowid""")
    for uid, day, body, response in rows:
        quiz = json.loads(body)
        domain, mode = quiz['domain'], quiz['mode']
        for number, (q, (pick, conf)) in enumerate(zip(quiz['items'], json.loads(response)), 1):
            if (uid, number) in voided:
                continue
            counts = totals.setdefault(domain, {}).setdefault(mode, [0, 0])
            ok = is_correct(q, pick)
            counts[0] += int(ok)
            counts[1] += 1
            pair = domain, q['concept']
            kind = kind_of(q)
            key = domain, mode, kind
            stat = breakdown.setdefault(key, dict(domain=domain, mode=mode, kind=kind,
                                                   hits=0, n=0, high=0, high_errors=0))
            stat['n'] += 1
            stat['hits'] += int(ok)
            if kind == 'open':
                stat['earned'] = stat.get('earned', 0) + pick
                stat['possible'] = stat.get('possible', 0) + q['possible']
            stat['high'] += int(conf == 'high')
            stat['high_errors'] += int(conf == 'high' and not ok)
            if mode != 'delayed':
                lessons[pair] = date.fromisoformat(day)
            elif pair in lessons:
                gap = (date.fromisoformat(day) - lessons[pair]).days
                if gap > 0:
                    group = domain, gap, kind
                    check = checks.setdefault(group, dict(domain=domain, days=gap,
                                                           kind=kind, hits=0, n=0))
                    check['hits'] += int(ok)
                    check['n'] += 1
            # Attribute only the first cross-day check after an explicit lesson.
            if mode == 'delayed' and pair in taught and taught[pair][0] < day:
                _, method = taught.pop(pair)
                if method:
                    stats = evidence.setdefault(method, [0, 0])
                    stats[0] += int(ok and conf != 'guess')
                    stats[1] += 1
            elif mode != 'delayed':
                taught[pair] = day, quiz.get('method')
            # Recognition, recall and open work are scheduled apart: one cannot vouch for another.
            state = memory.setdefault((*pair, kind), dict(domain=domain, concept=pair[1],
                                                          kind=kind, streak=0))
            exam = exams.get(domain)
            if exam and exam <= day and 'due' in state:
                state['due'] = state['full']  # The exam is over: back to the normal interval.
            if ok and mode in ('practice', 'repair') and 'due' in state:
                continue  # Practice success proves little; practice errors count below.
            checked = mode == 'delayed' and state.get('due', '9999') <= day
            if ok and (conf == 'low' or q.get('hint_used')):
                if state.get('due', '9999') <= day and not checked:
                    continue  # Only a delayed check settles an overdue review.
                state['streak'] = max(0, state['streak'] - 1)
                action = 'recall'
            elif not ok or conf == 'guess':
                state['streak'] = 0
                action = ('contrast' if not ok and conf == 'high' else
                          'scaffold' if not ok else 'recall')
            else:
                if state.get('due') and not checked:
                    continue  # Early success cannot postpone a scheduled check.
                if checked and state['full'] <= day:  # A check pulled in by an exam proves less.
                    state['streak'] = min(4, state['streak'] + 1)
                # Choices alone never show recall, so ask for it before a new setting.
                action = 'recall' if kind == 'choice' else 'transfer'
            interval = (1, 3, 7, 14, 30)[state['streak']]
            due = full = (date.fromisoformat(day) + timedelta(days=interval)).isoformat()
            if exam and due >= exam:
                last_call = (date.fromisoformat(exam) - timedelta(days=EXAM_BUFFER)).isoformat()
                due = last_call if day < last_call else due
            if state.get('due', '') > day:
                due, full = min(due, state['due']), min(full, state['full'])
            if state.get('last') == day:
                priority = ['contrast', 'scaffold', 'recall', 'transfer']
                action = min([action, state['action']], key=priority.index)
            state.update(last=day, action=action, due=due, full=full)
    for state in memory.values():
        full, exam = state.pop('full'), exams.get(state['domain'])
        if exam and exam <= today.isoformat():
            state['due'] = full
        elif exam:
            state['exam'] = exam
        state['ready'] = state['due'] <= today.isoformat()
    return dict(scores=totals, method_evidence=evidence,
                by_task=list(breakdown.values()), cross_day=list(checks.values()),
                plan=sorted(memory.values(), key=lambda s: s['due']))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--home', type=Path, default=os.getenv('IAL_HOME', '.ial'))
    commands = parser.add_subparsers(dest='cmd', required=True)
    build = commands.add_parser('build')
    build.add_argument('lesson', type=Path)
    commands.add_parser('grade').add_argument('response', type=Path)
    commands.add_parser('record').add_argument('event', type=Path)
    cancel = commands.add_parser('void')
    cancel.add_argument('id')
    cancel.add_argument('--item', type=int, help='question number, default all')
    cancel.add_argument('--reason', required=True)
    exam = commands.add_parser('exam')
    exam.add_argument('domain')
    exam.add_argument('day', nargs='?', help='YYYY-MM-DD, omit to remove')
    commands.add_parser('plan')
    args = parser.parse_args()
    db = connect(args.home)
    if args.cmd == 'build':
        out = args.home / (uuid4().hex + '.html')
        quiz = render(json.loads(args.lesson.read_text('utf8')), out)
        with db:
            db.execute('INSERT INTO quizzes VALUES (?,?)', (quiz['id'], json.dumps(quiz)))
        print(out.resolve())
        return
    if args.cmd == 'grade':
        result = grade(db, json.loads(args.response.read_text('utf8')), date.today())
    elif args.cmd == 'record':
        result = record(db, json.loads(args.event.read_text('utf8')), date.today())
    elif args.cmd == 'void':
        result = void(db, args.id, args.item, args.reason, date.today())
    elif args.cmd == 'exam':
        result = set_exam(db, args.domain, args.day, date.today())
    else:
        result = report(db, date.today())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        main()
    except sqlite3.IntegrityError:
        raise SystemExit('Already graded. Original score preserved.')
    except (ValueError, OSError, sqlite3.Error) as exc:
        raise SystemExit(str(exc))
