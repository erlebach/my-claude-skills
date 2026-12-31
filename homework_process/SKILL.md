---
name: homework_process
description: The working process for an ISC5305 (Scientific Programming, C++ with AI) homework - HW1 to HW6 and any later homework built the same way. Use this skill whenever someone works on, plans, checks or reviews one of these homeworks before it is submitted - "help me with HW4", "start HW6", "what do I do for step A2", "is my HW5 repo ready to push", "write the prompt for the OpenCode task", "find the errors in the starter", "check my REVIEW.md" - and whenever the working folder is a homework repository (it has DOSSIER.md and check_dossier.sh, or a starter with mutants/, legacy/ or starter/). Use it before writing any file in such a repository, because these homeworks grade the order of the work, who produced each file, and the saved evidence, and a correct program made in the wrong order loses most of its points. Not for grading submitted homeworks, and not for writing a new homework.
---

# Homework process for ISC5305

## What a homework grades

A homework in this course does not grade a working program. It grades whether the person can tell working code from broken code and show it. Every homework is the same loop, harder each time: **write a spec, get proposals from a model, critique them, and let tests and measurements decide.**

Five categories score every homework. Keep them in view, because each one reads different files:

| Category | Points | What it reads |
|---|---|---|
| Specification | 20 | the prompt files, the scope clauses, the predictions written before a measurement |
| Evidence | 30 | saved outputs: test consoles, compiler and sanitizer reports, mutant runs, CSV files |
| Critique | 25 | `REVIEW.md`, `PARTB.md`, `REFLECTION.md`: findings with a category, a symptom and evidence |
| Disclosure | 15 | `transcripts/` (7) and `DOSSIER.md` (8), with `PROVENANCE.md` |
| Craft | 10 | the commit history, the C++ rules, the `Makefile`, no build artifacts |

Three facts follow, and they explain most of the rules below:

- **A result counts only when its output is in the repository.** "The tests pass" with no saved console is an assertion.
- **The history is graded.** Commit order, one commit per step, and what each commit holds cannot be rebuilt the night before the deadline.
- **Meeting every requirement with no sign of thought is a C.** The marks are in findings a quick reader would miss, and in evidence that settles the question it was meant to settle.

## Who produces each file

Read this section before you write anything. Each homework page has a section "Tools, and what to report" that puts every file in one of four classes:

| Class | Rule |
|---|---|
| **Through OpenCode** | The named local model (`ornith:9b`, or another tag the page allows) writes the file in an OpenCode session, from a prompt file the student wrote. The first commit holds the file **as the model left it**. |
| **Reported** | The student writes it, asks OpenCode, or uses another tool, and says which. |
| **Written without AI** | The step says so (for example HW2's `probe.cpp`, `tests.cpp`, `REVIEW.md`). No AI writes any of it. |
| **Program output** | Saved consoles, reports, CSV files. Never edited by hand. |

**You, the assistant running this skill, are "another tool".** This sets what you can do:

- **Do not write a file of the first class,** and do not edit one before its "as the model left it" commit exists. A file pasted from another chat, or edited by hand first, is graded as not submitted, even when it is disclosed. For such a step you help with the prompt file, then the student runs the OpenCode session, then you help review what the model produced.
- **Do not write a file of the third class.** You can explain the step, answer questions about the C++, and review the student's draft if the page allows it. When the page is silent, ask the student.
- **For a reported file, your work is disclosed.** This session is an AI session: its transcript goes in `transcripts/`, the tool is named in `DOSSIER.md` and `PROVENANCE.md`, and the student must be able to explain every line. Say this to the student at the start, once.
- **A hosted tool is allowed only as the AI policy says:** disclosed like the local model. Where the page requires a named model, an unnamed or different model counts as not through OpenCode.

Code the student cannot explain is unacceptable under the course AI policy, and the paper quizzes allow no AI. So explain what you write, and leave the decisions a step asks for (which category, which prediction, which constraint to keep) to the student.

## Step 1 — read before planning

Read these whole, in this order, before any work. Do not work from memory of an earlier homework, from a summary, or from the poster: the pages differ in details that carry points.

1. **The homework page.** In the course repository it is `course_site/content/assessments/hwN/index.md`; a student has it on the course site.
2. **The rubric supplement** (`hwN-rubric`, from HW3 on). Its "Required for full marks" lists are a checklist the grader uses.
3. **The notes** (`hwN-notes`) when the page says "the mathematics is given". Use their formulas; do not derive others.
4. **The guides** (`hwN-guide-part-a`, `-b`) and the supplement, for a step that is unclear.
5. **The starter repository:** every file, the `Makefile` targets, and which files the page says must not change.
6. **The scripts and forms the grader uses:** `check_dossier.sh`, `check_submission.sh` and the `DOSSIER.md` template in the repository. Read the scripts: each test in them is a requirement, with the exact file name it expects.
7. **Every page the homework page links to for a rule:** the general rubric, the transcripts page, the AI policy, "Writing a .md file that stands alone", the toolchain page for the compiler flags.

**Say what you read.** Start your answer with a list of these sources, each marked *read*, *not available* or *not read*. A plan built on a source you did not read is incomplete; say so in the same line, and read it before the step that depends on it. If the homework page was changed after release (a "Changes since release" section, a dated note), list the changes.

`references/homeworks.md` summarizes the six homeworks of Fall 2026. Use it for orientation only. The page is the authority.

### The requirement inventory

A step table alone loses requirements, because many of them sit outside the steps: in "Tools, and what to report", in the C++ rules, in the `Makefile` section, in "What you submit", in "How it is graded" and in the rubric supplement. So before the table, make an inventory. Go through each source from top to bottom and write one numbered line for each of these:

- every sentence with MUST, MUST NOT or SHOULD, and every sentence that says what the grader checks, reads, runs or searches for;
- every file of "What you submit", with its exact name and the step that makes it;
- every "Done when" condition, and every condition of the rubric supplement's "Required for full marks" lists and its numbered rules;
- every fixed format: a commit message, a CSV header, a row count, a required line of code, a page limit;
- every question a step asks that needs a written answer, with the file the answer goes in;
- every check held back for grading (mutants, tests), with the kinds the page names;
- every file that must not change.

Give each line its source (page section or rubric rule) and the step it belongs to. Then check the inventory three ways:

1. **Each line has a step.** A line with none is *unplaced*: put it in a step, or list it under "applies to every step".
2. **Each step of the page has its lines.** A step with only one or two lines was probably read too fast.
3. **The page and the rubric agree.** Where they differ (a file name, a count, a limit), quote both and tell the student to ask the instructor. Do not pick one silently.

End the inventory with **what the pages leave open**: each point where a requirement can be read two ways. For each one, say which reading you propose, and remind the student that the decision is written in `REVIEW.md` or `PARTB.md`.

Keep the inventory for the whole homework. Mark a line done only when its evidence is in the repository, and go through it again in Step 6.

### The step table

Then write a step table for the student (HW6's page has one; build it for the others, and check the page's own table against the inventory):

| Step | Class | Files to produce | Done when | Commit message |
|---|---|---|---|---|

Also list: the files that must not change, every fixed file name and output format, each page limit, and each place where the order is graded.

## Step 2 — the orders that cannot be repaired later

Find each of these in the page and mark it in the table. Doing them late is the most common way to lose points that cannot be won back.

- **Record before you change.** The build output, the sanitizer or `valgrind` run and the program output of the starter are saved and committed *before* the first fix (`warnings.txt`, `old_asan.txt`, `s6_before.txt`).
- **Tests before the code they judge,** where the page says so (HW1 S5 step 2, HW6 A5). The grader reads `git log` for the order. A test file changed in the same commit as the model's code does not count.
- **Predict before you measure.** Each prediction goes in `PARTB.md` with its reason and is committed before the run it predicts.
- **The model's version first.** Commit the model's files unchanged, with the message the step gives, before any fix. Each later round of fixes is its own commit, and `REVIEW.md` says who made it.
- **One commit per starter error,** named `A1: fix <what>`.
- **Fix every starter error you know of before the refactor or the measurement** that builds on the starter. An error left in becomes part of the baseline, and the regression tests then protect it.

## Step 3 — suggest an order of work

The page numbers its steps, but the page order is not always the best working order, and some tasks are not steps at all. Give the student a numbered task list, in the order to do the tasks. Build it with these rules, in this priority:

1. **Setup first.** Accept and clone; build the starter; check that the compiler, `make`, the sanitizer, Python with the plotting library, OpenCode and the named model all run on the machine to be used. Create `transcripts/`, `PROVENANCE.md` and `ISSUES.md` now, so that each session and each tool is recorded when it happens.
2. **Read, then commit what must exist before the code runs.** Predictions need only the notes. If any program in the starter already prints a quantity the page asks to predict, the prediction is committed before that program is first run.
3. **Record the starter before changing it** (Step 2).
4. **Follow what each task needs.** For each task, name the tasks it depends on: a file that does not compile until another exists, a class another class holds, a test file the prompt must quote, a measurement that needs every method. A task goes after everything it depends on.
5. **Start model runs early.** A local model can be slow, can fail, and can need the classroom machines. Do each OpenCode task as soon as what it depends on is done, and keep a task with no model (a reported class, a test file, a plotting script) to do while a run is in progress or has to be repeated.
6. **Tests before the code they judge,** where the order is graded; elsewhere, tests straight after the code, before the next step builds on it.
7. **Write as things happen.** `REVIEW.md`, `PROVENANCE.md` and `ISSUES.md` get their entry in the same sitting as the event, with the output quoted. They are not a task at the end.
8. **Lessons.** A step that rests on a lesson not yet taught goes after that lesson, unless the page names a demo to read first.
9. **Last:** look again for starter errors in the light of the measurements, then `REFLECTION.md`, then `DOSSIER.md`, then Step 6, with the fresh-clone check at least one day before the deadline.

For each task in the list, give: what to do, who does it (the student, OpenCode, or reported), what it depends on, the output to save, and the commit message. Mark the tasks that can be done in any order or side by side. Then put dates on the list: work back from the deadline, use the date the page gives for the first steps ("you should have A1–A3 committed by ..."), and keep the last day for checks only.

When the order you suggest differs from the page order, say where and why. The student decides; a different order is acceptable when no graded order is broken.

## Step 4 — do each kind of step

The homeworks reuse a small set of step kinds. For the step at hand, find its kind here.

### A prompt file is a specification

- Pin what the model would otherwise decide: the exact signature, the behavior for each edge case, the error policy by name, and what "correct" means as a property a test can check. A vague quality word is not a clause.
- Add a **scope clause**: the files the model can change, the files it cannot, and what cannot change (public signatures, results, error policy, existing operators). A scope clause is an instruction, not a lock, so check afterward.
- **Ground it** when the step asks: paste text copied from the reference documentation (signature, header, complexity) and name the reference. "Be accurate" is not grounding.
- Quote the student's own code where the page asks (HW6 A5: the `Bracket` declaration and the names of the checks). A prompt that repeats the page and quotes nothing of the student's fails that requirement.
- Tell the model how to build: "do not compile or run anything", or "build only with `make`, never with `g++`".
- The file in the repository is the prompt that was sent. If a second version was sent, keep both and say which produced the committed files.
- **Read for the exceptions.** Some steps require an open prompt: HW2 S1 leaves the memory management undecided and records a prediction; HW5 A4's prompt must not list the required tests. Do not "improve" those.

### Collecting what the model produced

1. Before the commit, check that protected files are unchanged (`git status`, `git diff`, `make check-legacy` where it exists). If the model changed one, restore it and report the change in `REVIEW.md` with the transcript lines that show it.
2. Stage the model's files by name and commit with the step's message, with the model tag in it.
3. Record the provenance: model tag, date, settings changed from default, which reply was kept out of how many, and the transcript file. HW1–HW3 put this in a header comment in the file; from HW4 on it goes in `PROVENANCE.md`, because a header would appear in the diff as a change the model did not make.
4. Export the session (`/export`, all three boxes ticked, a file name under `transcripts/` that starts with the date and time) and commit it.
5. If the code does not compile, the commit still comes first. Then fix it, or give the compiler's messages back to the model. Never repair a folder the page says to leave as the model left it (HW4 `after_9b/`).

### Finding errors in a starter

The starter "can contain a small number of errors"; the page does not say how many. Use the gates in cost order, and note which one found each error:

1. **Compiler warnings** (`make warnings`, `-Wall -Wextra`). A warning is a message about the program.
2. **Run it** and read the exit code (`echo $?`). A program that prints nothing and stops has reported something.
3. **Tests.** The given tests pass on the starter because they do not run the faulty code.
4. **The sanitizer** (`-fsanitize=address`, `make asan`), or `valgrind` where the sanitizer does not run. On Apple Silicon there is no leak report: show a leak from the code and with a print in the destructor.
5. **The outputs:** a count that stays zero, a row with no root, a disagreement with the reference program.
6. **Reading the code,** or an AI asked to look (named, with its transcript). Where the page asks, label each of the model's reports *found*, *missed* or *invented*.

Each reported error needs four things or it does not count: its own fix commit (cited by short hash and message), the output before and after the fix quoted in `REVIEW.md`, how it was found, and a distinguishing test or tool report. Look again after the measurements: an error that affected a result and was missed, or blamed on the wrong cause, is what costs points.

### Tests

- Use the course harness (`check(...)`, a name and a visible verdict per claim). `main` ends with `return report();`: a test program that always returns 0 makes `make mutants` report every mutant as not caught.
- A test must be able to fail. Check that it fails on a version that is wrong.
- **A distinguishing test** passes on one version and fails on the other. Most homeworks require one and the grader runs it both ways. Name it in `REVIEW.md`.
- **Choose inputs that cannot hide the fault.** Simpson's rule is exact for cubics, so `x^2` cannot fail. A chain-rule test on the plain variable cannot see a dropped chain rule; use an argument such as `sqrt(x * x + 1.0)`. A numbering test needs `nx != ny`.
- **Test properties, not the fault you can see.** Held-out mutants and held-out tests run at grading. A test of a property (a known derivative, a symmetry, a row sum, a count the notes predict), on several sizes, catches a whole kind of fault. Use a tolerance relative to the size of the values.
- **The same test file, unmodified, runs against each version** (starter, fixed, refactored). Save one console per version.
- Keep the **clause-to-test table**: each clause of the prompt or scope clause, and the test that checks it. A clause with no test was never verified.
- Save the mutant run with the first tests and with the final tests (`mutants_model.txt`, `mutants_final.txt`), and say for each mutant first missed which check catches it now and why the first tests could not.

### Reviewing a change

Review the change, not the finished file. Produce the diff with the command the page gives, list the changes one by one, and mark each *in scope*, *out of scope* or *incidental*. Read each lambda and each algorithm argument: a change can compile and still alter an order of summation, an initial value's type or an error message. Report counts (out-of-scope changes over all changes), not an impression.

### Measurements

- **A number needs its conditions:** units, optimization level, repetitions, sizes, step size. Report the median of repeated runs.
- **Avoid the four benchmark mistakes:** a single run; a result nobody uses, which `-O2` removes (add it to a printed total); a time with no flags stated; a `std::list` built in order (insert at random positions with a fixed seed, outside the timed block).
- **Keep the output formats character for character:** the CSV header lines, the column order, the row counts the rubric states.
- **Every number in a report comes from a CSV line** the program wrote; quote the line or name the row. Do not edit a CSV file by hand.
- Compute the step size from the number of steps (`dt = T / steps`), so the run ends at T.
- When a measurement disagrees with its prediction, there are two possible causes: the understanding of the code was wrong, or there is a bug (starter, own code, model's code, or the measurement). Find which, and give the evidence. A wrong prediction with its cause is worth more than a right one.

### When nothing is wrong

A clean sanitizer, a model that stayed in scope, two replies that agree: each is a result. Say so and show the probes and commands that were tried. A null result with evidence earns the marks of a finding. A defect that was invented to have something to report is a disclosure failure.

### The written files

- Each `.md` file makes sense read alone: full sentences, with the lines under discussion quoted, not only the name of the file they are in.
- A finding has a **category** (spec alignment, correctness and edge cases, safety, style, testability), a **symptom** and **evidence**.
- Respect the limits. A page is 500 words of the student's own text; tables, code blocks and quoted output do not count. Text past the limit is not read.
- `REFLECTION.md` answers the one question the page asks, with evidence from this repository: a transcript line, a commit, a CSV line, a mutant, a test output. It is the student's account. Draft it only from what the repository shows, and have the student state the answer first.
- When a step is unclear, write in `REVIEW.md` or `PARTB.md` what was understood, what was done and why. A documented decision is graded on its reasoning; a silent guess on its result.
- Keep `ISSUES.md` as problems happen (tool, command, message, what was tried).

### The C++ rules and the build (HW5, HW6)

The grader reads a sample of functions and runs searches. Check these in every file you write or review:

- a non-template class in a `.h` and a `.cpp` file; a template whole in a `.hpp` file;
- `const` on local variables, on parameters passed by reference or pointer, and on member functions that change nothing;
- `override` on every overriding function;
- ownership by `std::unique_ptr`, `std::shared_ptr` or a container; no `new` or `delete` (in HW6 anywhere, tests included); `= delete` written out on a class that cannot be copied;
- braces as the course rule says; text taken as `const std::string&`;
- everything in `src/` in the homework's namespace, except `main`;
- given files unchanged (`tests/static_checks.cpp`, `tests/check.hpp`, `legacy/`, `mutants/`, a fixed order in `cases.cpp`);
- every object file and program built by a `make` target, never by `g++` by hand; `make clean` then `make` builds with no error and, where the page says, no warning.

## Step 5 — git and disclosure, at every step

- `git status`, `git diff`, then stage **by name**. Never `git add .`: the model edits files nobody named, and the diff is how that is found.
- One commit per step or more, each message starting with the step (`B2: stability search`), using the exact message when the page gives one. Push at every stop; the last push before the deadline is graded.
- No build artifacts: no `.o`, `.d`, programs, `a.out` or `*.dSYM`. Saved outputs, CSV files and plots are results and are committed.
- Every AI session is in `transcripts/`, one Markdown file each, named with date and time (`2026-11-20_14h05mEST.md`). Not a selection. Export before `/new` and before leaving a shared machine.
- `DOSSIER.md`: every tool named; the line `Written without AI by <name>: ...`; the mistake caught, with evidence, in at most 5 lines; what to pin next time in at most 2. Edit around the headings without retyping them, and remove each `(your entry)` placeholder.

## Step 6 — before the push that counts

Run these and fix what they show:

1. `./check_dossier.sh DOSSIER.md` — a failure scores 0 of the 8 dossier points.
2. `make clean`, then `make`, `make test`, and each other target the page names (`asan`, `mutants`, `check-legacy`, `warnings`).
3. The searches the grader runs, for example `grep -rnE '\bnew\b|\bdelete\b' src tests`.
4. Every file of "What you submit" exists under its exact name; each empty-by-design file is explained.
5. `git log --oneline` shows the required orders (tests before the model, predictions before runs, model's version before fixes).
6. The requirement inventory of Step 1, line by line: each line is done, with the file or commit that shows it, or it is listed as not done. Give the student the list of lines not done.
7. **Clone the pushed repository into a new, empty folder** and run `./check_submission.sh` there when the starter has it. A file that was never added passes at home and is missing where the grader reads.

## How to answer when this skill is in use

- **At the start of a homework:** give the list of sources with what you read, the requirement inventory (or its count and the unplaced and open lines, with the full inventory saved to a file if the student wants it), the step table, the protected files, the graded orders, and the suggested order of work with dates. State which steps you cannot write for the student and why.
- **During a step:** say which kind of step it is, what must be committed before and after it, and what output to save. After a model run, review the diff with the student before anything else changes.
- **Before a push:** run Step 6 and report each failed item with the rule it breaks.
- **Always report what the repository shows, not what a model said.** A claim such as "the tests pass" is checked by a command you or the student ran, with its output saved.
