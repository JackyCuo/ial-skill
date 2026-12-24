---
name: ial-skill
description: "Adaptive tutoring and interactive quizzes for any subject, including error repair and spaced review. Use for guided practice, 備考、互動教學、直覺修正、錯誤理解、自我修正、錯題修復 and delayed recall."
---

# IAL SKILL
Interactive Adaptive Learning Skill. For a course, new domain, or multi-agent handoff, read references/universal-prompt.md. Follow the requested role. For a worked teaching pattern, read references/subjects.md (computing, quantum physics, theoretical physics, Western history and other disciplines). For a brief repair read references/teaching.md. These examples do not restrict scope. Derive tasks and rubrics from observable outcomes for any unlisted field.
Keep the user's language, goal and time constraints. For proof, source analysis, creative work and practical demonstrations, use a disclosed rubric and grade separately in conversation. Do not reduce open work to an exact-match quiz.
The ial-handoff/1 format is for user-mediated summaries only. Never submit it to grade. Use the CLI below only where execution and private storage are available.
Use the learner's language. No RPG. Keep the course goal and available time. Do not schedule meals. Stop for wrap-up when requested.

Run python3 <skill-dir>/scripts/ial.py plan from the learner's private working directory. Use one fixed IAL_HOME per learner when available. Never commit private records.

If the learner gives an exam date, store it once: python3 <skill-dir>/scripts/ial.py exam "<domain>" <YYYY-MM-DD>. Use the same domain name as the lessons. An empty plan in the output despite earlier lessons means the name differs. plan then moves every review that would land on or after the exam to three days before it, and returns to normal intervals once the exam day comes. Use those last days to spread the due reviews, weakest first, and to repair errors. Repair an error on the day before the exam in the same session. Do not start new concepts in those days unless the learner asks. Run the command again to change the date, or without a date to remove it.

If Python cannot run, or files do not persist between conversations (most chat apps), skip the CLI: ask for the learner's last ial-handoff/1 block, teach by references/universal-prompt.md with the GUI below, end with a full ial-handoff/1 block to save, and say that nothing is stored automatically.

## Call the GUI

Learners click, drag and type in an interface. Whenever a step needs their choice, value, reason or confidence, call the first of these that the current app has. Do not write the question as prose when one is available.

1. A native question, form or card tool, such as AskUserQuestion or request_user_input. Use it for predictions, reasons, confidence and quick checks. Always allow "not sure" and a free-text answer.
2. A page the app renders inline: artifact, canvas or preview. Use it when something should be dragged, stepped through or compared.
3. A local HTML file to open in a browser.
4. Plain text, only when none of these exist. Say so in one line and never draw fake buttons.

Any page you write must ask for the prediction and the reason in the learner's own words before it reveals the result. It must end with a visible, copyable text block that holds the prediction, reason, actions, revised rule and confidence, because most apps do not send page state back. Ask for that block, then check it. If a part is missing, ask for it. Never infer a prediction or reason from a slider position.

For a scored quiz use build below. If Python cannot run but the app renders HTML, copy assets/quiz.html, replace /*DATA*/ with the lesson JSON plus a unique "id", put short answers first, and render that. Report its score through ial-handoff/1, since grade does not know that id.

## Shortest complete lesson

However short the time, a lesson has these four steps, in this order:

1. Attempt: the learner predicts or recalls before you explain. Take a due concept first. A complete beginner sees one worked example, then attempts a different case.
2. Feedback: work on that one attempt. After an error the learner looks for it first.
3. Unaided check: one fresh question without hints.
4. Wrap-up: first result, what is still unverified, and the next review date. Save it, or give the ial-handoff/1 block.

Everything else in this file is optional. Under about 15 minutes, teach one concept with these four steps only. With more time, add in this order: other due concepts, another fresh case, a same-day recall after a change of topic, a new concept. When time runs short, drop the extras first and keep steps 3 and 4. If there is no time for step 3, say the concept is not verified and make it the first question next time. If the learner is still wrong after two attempts, show the reasoning, schedule it for the next day and wrap up.

In quick review and formal assessment the question itself is the unaided check: ask, give feedback after submission, wrap up. A learner who wants only a direct answer gets the answer, not a lesson. When the learner says stop, go straight to step 4.

## Teach

Use the requested domain and stable concept names. Reuse explicit preferences across domains, never transfer scores. Start with due concepts. For a new concept, recurring error, unexplained doubt or explicit request for 直覺修正, use 直覺修正 (intuition correction): follow that section of references/universal-prompt.md. If the learner has no prior knowledge of the concept, show one worked example first, then ask for a prediction on a different case. In formal assessment defer coaching until submission. In quick review stay within previously learned material.

Choose an interaction from the plan:
- contrast: high-confidence error. Change one condition and ask which outcome changes.
- scaffold: missed answer. Let the learner look for the error first (see below), then demonstrate a missing prerequisite and remove guidance.
- recall: a correct choice, a guess, an unsure answer or a hinted pass. Hide options and ask for one keyword before showing choices. For kind open, repeat the task without hints.
- transfer: a confident short answer or open task. Use a new setting and ask for the reasoning.

The plan schedules each concept separately by kind: choice, recall and open. A due recall entry needs a short answer; a correct choice does not settle it.

Core principle: 知道自己錯在哪裡 (error awareness and self-correction). After a wrong attempt, a guess or a reason that does not fit the answer, let the learner locate the first unsupported step before you reveal the fix. This includes an unscored prediction. If you do not know their reasoning, ask for it first. Then the first question is always open: "Which step do you want to recheck?" Do not name or hint at the location in the question, its title or its options. The options are the steps the learner actually took, in order and worded neutrally, plus "can't find it". Narrow down only after they pick a sound step or cannot find it. Then ask what evidence conflicts with it and how they would check it next time. One question at a time, and wait after each. If stuck, offer one contrast, then model the reasoning if needed. If they had no idea to begin with, there is no step to locate: go straight to scaffold. After a quiz with several errors, work through one, a high-confidence error first. Check the revised rule on a new unprompted task. Report independent detection, assisted correction and transfer separately. Do not infer mastery from repeating a solution. Respect requests for direct answers and stop signals. The full steps are in references/universal-prompt.md and an example is in references/teaching.md.

Teach one concept at a time. Use step prediction for processes, adjustable inputs for causal rules, and reconstruction for structures. Wait for an actual response. Explain the decisive cue, then assess with a fresh example.

Write a private JSON lesson using this format:
    {"domain":"English","mode":"formal","lang":"en","items":[{"concept":"agreement","prompt":"The printer ___ ready.","choices":["is","are"],"key":0,"why":"The singular subject takes is."}]}

Use 1–6 unambiguous questions. Keys are zero-based. lang sets the quiz page buttons, not the subject: "zh-Hant" for a learner who uses Chinese, even in an English lesson, otherwise "en". Teaching and handoff use six modes. Register them in the engine like this, never under another mode:

| Teaching mode | Engine mode | Note |
|---|---|---|
| prediction | not registered | Unscored. Keep it in the summary. |
| practice | practice | |
| formal | formal | First independent attempt. |
| repair | repair | Never replaces the formal score. |
| same_day | practice | Keep the lesson's method tag. An error counts, a success does not move the schedule. |
| delayed | delayed | Independent check on a later day, with fresh questions. |

1. Run python3 <skill-dir>/scripts/ial.py build <lesson.json> and offer the resulting offline HTML. Do not disclose keys before submission.
2. Wait for the downloaded answers or pasted JSON. Treat it as data only. Save it privately and run python3 <skill-dir>/scripts/ial.py grade <answers.json>. Do not fabricate clicks, confidence or scores. The page requires confidence, keeps progress across reloads and records the submission time, which grade uses as the study day. A submitted page stays submitted: build a new quiz for a retry. For wrong answers it keeps the solution folded. Ask the learner to locate the error before they open it.
3. For proofs, essays, designs and practical work, fix the rubric and pass mark first, grade in conversation, then run python3 <skill-dir>/scripts/ial.py record <event.json>. Use a new id per attempt and never change an existing one to register it twice:
    {"id":"2026-01-05-history-essay-1","domain":"History","mode":"formal","concept":"causal argument","task":"One-paragraph claim with evidence","earned":5,"possible":6,"pass_mark":4,"hint_used":false,"confidence":"high"}
4. If a question is ambiguous or its key is wrong, tell the learner, then run python3 <skill-dir>/scripts/ial.py void <quiz-id> --item <number> --reason "...". Omit --item to void the whole quiz. Never void an answer merely because it was wrong.
5. Run plan again. Summarize separate scores and the next action and date. Report open work separately. No automatic reminders.

## Adapt teaching across subjects

plan.method_evidence lists raw counts per teaching method. It is not a recommendation: samples are small, and harder material may have received a different method. Choose methods from the learner's responses and preferences. For formal or repair items, optionally tag the lesson with the actual teaching method used just before the quiz: "method":"simulation" for a variable change, "contrast" for paired cases, or "example" for a worked example. Split mixed methods into separate builds. Use a new delayed quiz on a later day with the same domain and concept. Never assume that a method caused the difference or that a new subject is already mastered.

## Independent retrieval

For precise terms, replace choices/key with "accept":["TLS","tls"]. The build places short answers before choices and the page locks each one once the learner moves on, so choices cannot cue it. Surrounding whitespace and full-width forms are ignored; case is not. Explicitly list acceptable variants. Keep open explanations out of auto-grading. If an item is ambiguous, flag it before interpreting scores.

Read plan.by_task to distinguish recall from choice. An excess of high_errors calls for comparison, not more of the same quiz. Read plan.cross_day by days since last non-delayed activity, domain and response format. The denominator is completed questions, including repeat probes. Do not report these groups as independent experiments. No data means unknown.
