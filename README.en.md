# IAL SKILL

[繁體中文](README.md) · **English**

**Interactive Adaptive Learning Skill**

A teaching skill for AI agents. It works for any subject and asks learners to predict, try things out and prove what they remember.

- **I · Interactive**: Predict, change one condition, compare the result. Every action asks the learner to make a judgment.
- **A · Adaptive**: Actual errors, confidence and results on later days decide what comes next: fill a gap, compare two cases or move to a new setting.
- **L · Learning**: Recognizing an answer, recalling it and using it in a new case are checked separately.
- **SKILL**: The teaching flow, an offline quiz page and a local study log, packaged in a format many AI agents can read.

The prompt and demo are written in Traditional Chinese. The instructions tell the AI to teach in the learner's own language, and the quiz page has an English interface.

## Web demo: four ways to teach

**[Try the demo](https://jackycuo.github.io/ial-skill/)** (in Chinese). To use it offline, download [demo/index.html](demo/index.html) and open it in a browser. Reloading the page clears your answers. Every subject starts with an unscored prediction.

| Subject | Method | What you do |
|---|---|---|
| Physics | Intuition correction | Compare your prediction with a spring's period |
| Computing | Step-by-step tracing | Predict where the next address lands, then check it one byte at a time |
| English | Minimal contrast | Predict which noun controls the verb, then switch each between singular and plural |
| Western history | Source comparison | Predict what two made-up sources will say, then judge how far their evidence reaches |

## Intuition correction

"If the block is four times heavier, does each swing take four times as long?" Pick an answer, then a reason. Drag the slider to compare the periods at 1, 4 and 9 kg, and choose the rule that explains what you saw. Then switch to a lighter block and test whether the rule still works.

After a wrong answer, the AI first asks which step you want to recheck, without pointing to the error, then offers a comparison or an example, and finally checks with a new question. You can ask for the direct answer at any time.

The full steps are in the [intuition correction section of the universal prompt](skills/ial-skill/references/universal-prompt.md#直覺修正).

With the universal prompt, the AI can ask about reasons in the learner's own words. The web demo uses preset options. It does not interpret free text or track progress across days. Predictions and revisions are not scored, and the first attempt is kept apart from repair results.

## How a lesson works

Start with a question that exposes a difference. For example, with 1024-byte pages, what happens to the page number and the offset when the address goes from 1023 to 1024? Predict, try it, then answer a fresh question without help.

```mermaid
flowchart TD
    A["Goal and current progress"] --> B{"Any concept due for review?"}
    B -->|Yes| C["Recall it without hints"]
    B -->|No| D["Predict the result of a new case"]
    C --> E["Try, compare and explain"]
    D --> E
    E --> F{"Can you answer a new question alone?"}
    F -->|Not yet| G["Find the misunderstanding, show it another way"]
    G --> E
    F -->|Yes| H["Schedule a check on a later day"]
    H -.->|Next session| B
```

However short, a lesson has four steps: **attempt, feedback, unaided check, wrap-up**. Everything else depends on the time available.

## The AI uses the interface

The skill tells the AI to use whatever interface its app offers instead of only typing questions:

1. The app's own question, form or card tool
2. An interactive page shown in the conversation
3. An HTML file opened in a browser
4. Plain text, only when nothing else is available

Interactive pages collect the prediction and the reason before showing the result. They end with a block of text to copy back to the AI, because many apps do not return what happened on the page.

## How teaching adapts

The left side tracks concepts within a subject. The right side counts how each teaching method did on later days. A method that worked before can be tried in a new subject, but the learner's ability there still has to be checked.

```mermaid
flowchart TD
    A["Finish a quiz and import the answers"] --> B["Private SQLite log"]
    B --> C["Group by subject and concept"]
    B --> D["Group by teaching method"]
    C --> E["Find weak points and review dates"]
    D --> F["List raw counts per method"]
    E --> I["Teacher plans the next round"]
    F -->|For reference only| I
    I -.->|Check with new questions| A
```

**[Full diagram guide](docs/05-diagrams.md)** (in Chinese) · [Teaching](docs/05-diagrams.md#teaching) · [Data and scheduling](docs/05-diagrams.md#engine) · [Agent handoff](docs/05-diagrams.md#handoff) · [Research plan](docs/05-diagrams.md#research)

## Start here

**[Universal prompt: copy all of it and paste it into any AI](skills/ial-skill/references/universal-prompt.md)**

At the end, add "I want to learn ___, and I want to be able to ___ on my own." A topic alone is enough. Any subject, level or tool is fine. The teaching instructions work anywhere; interactive pages and automatic saving depend on what the app allows.

- [Subject examples and grading rubrics](skills/ial-skill/references/subjects.md)
- [Short entry point and handoff for other agents](docs/04-agent-portability.md)

| Example | Ability to check | Question set (JSON) |
|---|---|---|
| Computing | Predict address translation and what stays constant | [Paging](examples/subjects/computing.json) |
| Quantum physics | Tell amplitude, probability and finite counts apart | [Measurement](examples/subjects/quantum.json) |
| Theoretical physics | Derivation, units and scaling | [Harmonic oscillator](examples/subjects/theory.json) |
| Western history | Judge what a source represents and what shows cause | [Made-up sources](examples/subjects/history.json) |

To try one, replace examples/demo.json in the build command below. Each set has two questions and checks only part of the ability. Full derivations, essays and practical work need a rubric.

## Install it in your AI

The skill uses the common `SKILL.md` format and is not limited to Codex. The only folder you need is [skills/ial-skill](skills/ial-skill).

| Your AI | How to install |
|---|---|
| Codex, Muse Code | Copy the folder into your project's `.agents/skills/` |
| Claude Code | Copy the folder into your project's `.claude/skills/` |
| ChatGPT, Claude on the web | Zip the folder and upload it on the Skills page. Availability depends on your plan |
| Muse app and other chat-only AIs | Paste the full [universal prompt](skills/ial-skill/references/universal-prompt.md) |

The ZIP must have the `ial-skill` folder at the top level:

```sh
cd skills && zip -r ../ial-skill.zip ial-skill
```

Chat apps usually do not keep files, so progress is not remembered automatically. Say "完整存檔" (full save) at the end, then paste that block into your next conversation to continue. See [using it with other agents](docs/04-agent-portability.md) for the differences.

If you are moving from an older version, back up your changes and disable the old `ial-core` copy so that both do not run at once. Keep your study data folder to continue where you left off.

Try this in a new conversation:

> Use ial-skill to teach me opportunity cost in 15 minutes. Let me make a choice first, then change the situation, and finally test whether I can explain the reason myself.

## Run it offline

Requires Python 3.10 or later, with no extra packages. From the project root:

```sh
python3 skills/ial-skill/scripts/ial.py build examples/demo.json
```

Open the HTML file it prints, finish the quiz and download your answers. Replace the path below with your file.

```sh
python3 skills/ial-skill/scripts/ial.py grade "/path/to/result.answers.json"
python3 skills/ial-skill/scripts/ial.py plan
python3 -m unittest discover -s tests -v
node tests/quiz.cjs && node tests/demo.cjs
```

### Set an exam date

```sh
python3 skills/ial-skill/scripts/ial.py exam "English" 2027-01-20
```

The subject must match the `domain` used in the quizzes. Reviews that would land on or after the exam move to three days before it, which leaves time to spread them out and repair errors. Normal intervals return on the exam day. Run it again to change the date, or leave out the date to remove it.

### Register open-ended work

For derivations, essays, designs and practical work, share the rubric and pass mark first. After a teacher grades the work, register it so that it is scheduled for review too.

```json
{"id":"2026-01-05-history-essay-1","domain":"History","mode":"formal","concept":"causal argument","task":"One-paragraph claim with evidence","earned":5,"possible":6,"pass_mark":4,"hint_used":false,"confidence":"high"}
```

```sh
python3 skills/ial-skill/scripts/ial.py record "/path/to/event.json"
```

Use a new `id` for every attempt; duplicates are rejected. Work passes when it reaches `pass_mark`. A pass that needed hints does not lengthen the review interval.

### Void a faulty question

```sh
python3 skills/ial-skill/scripts/ial.py void "QUIZ_ID" --item 2 --reason "Wrong answer key"
```

The quiz ID is in the answer file's name and in the output of grade. Question numbers match the quiz page. Leave out `--item` to void the whole quiz. The original answers and the reason are kept, but no longer count toward scores or the plan.

Private records are stored in `.ial/study.db` in the working folder. To use one log across projects, set a fixed `IAL_HOME` for each person. Back up the whole folder when nothing is writing to it. The data is not encrypted, so do not commit it to Git. The offline HTML contains the answers and is meant for self-study. Answers must be imported by hand; there is no background sync.

## Research and design

1. [From personal observations to research questions](docs/01-observations.md)
2. [From research questions to a teaching flow](skills/ial-skill/references/teaching.md)
3. [How to check retention and transfer](docs/03-evaluation.md)

These documents are in Chinese. Teaching is adjusted by rules you can trace. No controlled study has shown that any of these methods works for everyone.

## Recognition and recall are separate

The [mixed English example](examples/recall.json) asks for a short answer without hints, then a multiple-choice answer. Short answers always come first and lock once you move on. `accept` takes only the listed strings. It ignores surrounding spaces and full-width characters, but not upper and lower case, so list every reasonable spelling. Essays are graded separately. For multiple choice, `key` counts from 0. Each question is worth one point, and "Can't recall" scores zero. Every other answer needs a confidence level before you can continue, and an unfinished quiz cannot be submitted.

Progress and submitted results are saved in the browser, so reloading continues where you left off. A submitted quiz cannot be redone. Clearing browser data or switching browsers gets around this, and an offline page cannot fully prevent it. Build a new set for a retest.

The quiz page is in Chinese by default. Add `"lang":"en"` to the lesson JSON for English buttons and messages. The questions themselves are not translated.

- `scores` lists [correct, total] by subject and by mode: practice, formal, repair and delayed.
- `by_task` separates choice, recall and open. Open work also shows total earned / possible. Each group lists high_errors / high, and older records without confidence are not counted as high.
- `cross_day` groups results by days since the last non-delayed activity, using the day the quiz was answered, or the import day for older files without a time. It counts questions, so one concept may appear more than once. Checks with no earlier activity, or on the same day, are left out.
- `plan` suggests contrast, scaffold, recall or transfer. A confident correct short answer or open task leads to a new setting; a correct choice leads to recall without options first. Choice, recall and open are scheduled separately for each concept, so a correct choice cannot cancel a failed recall. Intervals are 1, 3, 7, 14 and 30 days. Only a confident success on a due delayed check lengthens the interval. An unsure or hinted success steps back one level, and a guess starts over. An error in any mode moves the review to the next day. Success in practice or repair does not change the schedule.
- `method` can record how the concept was taught: contrast, simulation or example. The first later-day answer after each non-delayed activity goes into method_evidence, and a correct guess does not count as a success. Only raw counts are shown, with no recommendation: with few samples, equally good methods often look different, and methods are used on material of different difficulty.

## Credits

- **Concept and production**: [JackyCuo](https://github.com/JackyCuo) · learning method, product direction and requirements
- **AI collaboration**: OpenAI Codex · code, interactive pages, documentation and tests

## License

© 2026 JackyCuo · [MIT License](LICENSE)

The code, teaching documents, prompt and web demo are released under the MIT License. If you use, modify, distribute or sell them, keep the original copyright and license notice in all copies or substantial portions.
