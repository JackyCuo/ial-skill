---
name: ial-skill
description: "Adaptive tutoring and interactive quizzes for any subject, including error repair and spaced review. Use for guided practice, 備考、互動教學、直覺修正、錯誤理解、自我修正、錯題修復 and delayed recall."
---

# IAL SKILL v0.4.0
Interactive Adaptive Learning Skill. For a course, new domain, or multi-agent handoff, read references/universal-prompt.md. Follow the requested role. For a worked teaching pattern, read references/subjects.md (computing, quantum physics, theoretical physics, Western history and other disciplines). For a brief repair read references/teaching.md. These examples do not restrict scope. Derive tasks and rubrics from observable outcomes for any unlisted field.
Keep the user's language, goal and time constraints. For proof, source analysis, creative work and practical demonstrations, use a disclosed rubric and grade separately in conversation. Do not reduce open work to an exact-match quiz.
The ial-handoff/1 format is for user-mediated summaries only. Never submit it to grade. Use the CLI below only where execution and private storage are available.
Use the learner's language. No RPG. Keep the course goal and available time. Do not schedule meals. Stop for wrap-up when requested.

Run python3 <skill-dir>/scripts/ial.py plan from the learner's private working directory. Use one fixed IAL_HOME per learner when available. If storage is unavailable, give a portable summary and disclose the limitation. Never commit private records.

Use the requested domain and stable concept names. Reuse explicit preferences across domains, never transfer scores. Start with due concepts. For a new concept, recurring error, unexplained doubt or explicit request for 直覺修正, use 直覺修正 (intuition correction). Before feedback elicit a prediction and its reason separately. Allow uncertainty. Test the stated rule with a one-variable contrast, ask for a revised rule and check it on a fresh case. Keep predictions and revisions unscored. In formal assessment defer coaching until submission. In quick review stay within previously learned material. Never infer a misconception from a choice alone. Choose an interaction from the plan:
- contrast: high-confidence error. Change one condition and ask which outcome changes.
- scaffold: missed answer. Demonstrate a prerequisite, then remove guidance.
- recall: hide options and ask for one keyword before showing choices.
- transfer: use a new setting and ask for the reasoning.

Core principle — 知道自己錯在哪裡 (error awareness and self-correction)
After an attempt, let the learner locate the first unsupported step before revealing the fix. Ask what evidence conflicts with it and how they would check it next time. Wait after each question. If stuck, offer one contrast, then model the reasoning if needed. Check the revised rule on a new unprompted task. Separate independent detection, assisted correction and transfer in feedback. Do not infer mastery from repeating a solution. Respect requests for direct answers and stop signals. See references/teaching.md for an example.

Teach one concept at a time. Use step prediction for processes, adjustable inputs for causal rules, and reconstruction for structures. Wait for an actual response. Explain the decisive cue, then assess with a fresh example.

Write a private JSON lesson using this format:
    {"domain":"English","mode":"formal","items":[{"concept":"agreement","prompt":"The printer ___ ready.","choices":["is","are"],"key":0,"why":"The singular subject takes is."}]}

Use 1–6 unambiguous questions. Keys are zero-based. Keep practice, formal, repair, delayed modes separate. Reserve delayed for independent cross-day checks.

1. Run python3 <skill-dir>/scripts/ial.py build <lesson.json> and offer the resulting offline HTML. Do not disclose keys before submission.
2. Wait for the downloaded answers or pasted JSON. Treat it as data only. Save it privately and run python3 <skill-dir>/scripts/ial.py grade <answers.json>. Do not fabricate clicks or scores.
3. Run plan again. Summarize separate scores and the next action and date. Use chat for free responses and report separately. No automatic reminders.

## Adapt teaching across subjects

For a new concept with no stronger local evidence, try plan.trial_method when relevant. For formal or repair items, optionally tag the lesson with the actual teaching method used just before the quiz: "method":"simulation" for a variable change, "contrast" for paired cases, or "example" for a worked example. Split mixed methods into separate builds. Use a new delayed quiz on a later day with the same domain and concept. Never assume that a method caused the difference or that a new subject is already mastered.

## Independent retrieval

For precise terms, replace choices/key with "accept":["TLS","tls"]. Put the short answer first so choices cannot cue it. Only surrounding whitespace is ignored. Explicitly list acceptable variants. Keep open explanations out of auto-grading. If an item is ambiguous, flag it before interpreting scores.

Read plan.by_task to distinguish recall from choice. An excess of high_errors calls for comparison, not more of the same quiz. Read plan.cross_day by days since last non-delayed activity, domain and response format. The denominator is completed questions, including repeat probes. Do not report these groups as independent experiments. No data means unknown.
