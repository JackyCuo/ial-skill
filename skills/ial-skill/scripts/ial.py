"""Local quiz renderer and append-only study log. Python 3.10+."""
import argparse
import json
import os
import sqlite3
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

MODES = ('practice', 'formal', 'repair', 'delayed')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(s):
    return isinstance(s, str) and bool(s.strip())


def is_correct(q, pick):
    if 'accept' in q:
        return isinstance(pick, str) and pick.strip() in q['accept']
    return pick == q['key']


def validate(lesson):
    require(isinstance(lesson, dict) and label(lesson.get('domain')), 'Missing domain')
    require(lesson.get('mode') in MODES, 'Unknown mode')
    require(lesson.get('method') in (None, 'contrast', 'simulation', 'example'),
            'Unsupported teaching method')
    items = lesson.get('items')
    require(isinstance(items, list) and items, 'Empty quiz')
    for q in items:
        require(isinstance(q, dict) and all(label(q.get(k)) for k in
                ('concept', 'prompt', 'why')), 'Missing concept, prompt or why')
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
    quiz = dict(lesson, id=uuid4().hex)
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
    """)
    return db


def grade(db, response, today):
    require(isinstance(response, dict) and label(response.get('id')), 'Missing quiz ID')
    uid = response['id']
    row = db.execute('SELECT body FROM quizzes WHERE id=?', (uid,)).fetchone()
    require(row, 'Unknown quiz ID. Use the original study directory.')
    quiz = json.loads(row[0])
    answers = response.get('answers')
    require(isinstance(answers, list) and len(answers) == len(quiz['items']), 'Incomplete quiz')
    results = []
    for q, pair in zip(quiz['items'], answers):
        require(isinstance(pair, list) and len(pair) == 2, 'Malformed answer')
        pick, confidence = pair
        if 'accept' in q:
            require(label(pick) or (type(pick) is int and pick == -1), 'Invalid recall')
        else:
            require(type(pick) is int and -1 <= pick < len(q['choices']), 'Invalid selection')
        require(confidence in (None, 'high', 'low', 'guess'), 'Invalid confidence')
        results.append(is_correct(q, pick))
    with db:
        db.execute('INSERT INTO attempts VALUES (?,?,?)',
                   (uid, today.isoformat(), json.dumps(answers)))
    return {'mode': quiz['mode'], 'score': sum(results), 'total': len(results), 'correct': results}


def report(db, today):
    totals, memory, taught, evidence = {}, {}, {}, {}
    breakdown, lessons, checks = {}, {}, {}
    rows = db.execute("""SELECT day, body, answers FROM attempts JOIN quizzes USING(id)
                         ORDER BY day, attempts.rowid""")
    for day, body, response in rows:
        quiz = json.loads(body)
        domain, mode = quiz['domain'], quiz['mode']
        counts = totals.setdefault(domain, {}).setdefault(mode, [0, 0])
        for q, (pick, conf) in zip(quiz['items'], json.loads(response)):
            ok = is_correct(q, pick)
            counts[0] += int(ok)
            counts[1] += 1
            pair = domain, q['concept']
            kind = 'recall' if 'accept' in q else 'choice'
            key = domain, mode, kind
            stat = breakdown.setdefault(key, dict(domain=domain, mode=mode, kind=kind,
                                                   hits=0, n=0, high=0, high_errors=0))
            stat['n'] += 1
            stat['hits'] += int(ok)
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
            state = memory.setdefault(pair, dict(domain=domain, concept=pair[1], streak=0))
            if mode in ('practice', 'repair') and 'due' in state:
                continue
            if not ok or conf in ('guess', 'low'):
                state['streak'] = 0
                action = ('contrast' if not ok and conf == 'high' else
                          'scaffold' if not ok else 'recall')
            else:
                if state.get('due') and (mode != 'delayed' or state['due'] > day):
                    continue  # Early success cannot postpone a scheduled check.
                if mode == 'delayed' and state.get('due', '9999') <= day:
                    state['streak'] = min(4, state['streak'] + 1)
                action = 'transfer' if state['streak'] else 'recall'
            interval = (1, 3, 7, 14, 30)[state['streak']]
            due = (date.fromisoformat(day) + timedelta(days=interval)).isoformat()
            if state.get('last') == day:
                priority = ['contrast', 'scaffold', 'recall', 'transfer']
                action = min([action, state['action']], key=priority.index)
                due = min(due, state['due'])
            state.update(last=day, action=action, due=due, ready=due <= today.isoformat())
    rates = {k: hit / n for k, (hit, n) in evidence.items() if n >= 5}
    candidate = None
    if len(rates) >= 2:
        first, second = sorted(rates, key=rates.get, reverse=True)[:2]
        if rates[first] - rates[second] >= 0.10:
            candidate = first
    return dict(scores=totals, method_evidence=evidence, trial_method=candidate,
                by_task=list(breakdown.values()), cross_day=list(checks.values()),
                plan=sorted(memory.values(), key=lambda s: s['due']))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--home', type=Path, default=os.getenv('IAL_HOME', '.ial'))
    commands = parser.add_subparsers(dest='cmd', required=True)
    build = commands.add_parser('build')
    build.add_argument('lesson', type=Path)
    commands.add_parser('grade').add_argument('response', type=Path)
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
