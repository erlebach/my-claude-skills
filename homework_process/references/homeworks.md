# The six homeworks of Fall 2026

Orientation only. The homework page and its rubric supplement are the authority; read them before any work. Source pages in the course repository: `course_site/content/assessments/hwN/index.md`, with `hwN-rubric`, `hwN-guide-part-a`, `hwN-guide-part-b`, `hwN-notes` and `hwN-supplement` where they exist. The old versions are at `hw5v1*` and `hw6v1*`; do not use them.

Shared by all six: `DOSSIER.md` with `check_dossier.sh`, `transcripts/`, `REFLECTION.md` (2 pages), commits named by step, no build artifacts, and the rubric's five categories.

| HW | Modules | Subject | Through OpenCode | The requirements that carry the marks |
|---|---|---|---|---|
| 1 | 1–2 | Simpson's rule as a free function; a `Vector1D` class | `AGENTS.md`, `impl_a.cpp`, `impl_b.cpp`, `vector1d_ai.hpp`, kept verbatim | a test that distinguishes the two implementations; the pair `s6_before.txt` / `s6_after.txt` showing a suite that passes on a broken class |
| 2 | 3–4 | a `Matrix` that owns heap memory, then a Rule-of-0 refactor | `matrix_ai.*`, `matrix_raii.*`; `probe.cpp`, `tests.cpp`, `ASAN.md`, `REVIEW.md` are written with no AI | all four gates; the same `tests.cpp`, unmodified, and the same sanitizer run on both versions |
| 3 | 5–6 | a container choice, ungrounded then grounded; four diagnostics for one bad template call | `reply_1.cpp`, the A3 explanation, `reply_2.cpp` | one test or gate applied to both replies; the four compiler outputs in `errors/`, verbatim, with line counts |
| 4 | 7–8 | a loop-to-algorithm refactor reviewed as a diff; `std::vector` against `std::list`, measured | the refactor in `after_9b/` | starter errors fixed in `before/`, one commit each; every change classified; the two-half suite; 20 cells predicted, then timed at `-O2` and `-O0` |
| 5 | 9–11 | a 2D heat solver around a legacy Chebyshev library | the `ChebD2` wrapper (A2), the first mutant tests (A4), the AB2 stepper (B1) | `legacy/` unchanged; all mutants caught, held-out ones included; stability, cost and error measurements from CSV files |
| 6 | 12–13 | root-finding on Colebrook's equation, with an error hierarchy | the `Dual<T>` extensions (A2), the error hierarchy (A4), `SafeguardedNewton` (A5) | A5 tests committed before the model; 12 mutants; held-out solver tests; no `new` or `delete`; every number from a CSV line |

## Details that are easy to miss

**HW1.** The prompt pins the signature, `n <= 0`, `a > b`, `a == b`, odd `n` and the error policy. The prompt must decide what an odd `n` does. Test with a function Simpson only approximates (`sin`, `exp`). In S5 the interface tests are committed before the class is assessed; in S6 the first console is saved before the invariant tests are added. `opencode run` needs `--format json`, or the transcript file is empty.

**HW2.** The first prompt leaves the memory management open on purpose and records a prediction. The second prompt carries the clause "the public interface must not change, and `tests.cpp` must pass unmodified". Three required tests: copy independence, self-assignment, a moved-from object that is still valid. Hand-edits to a model's reply go in a separate commit.

**HW3.** Do not name the container in `prompt_1.md`. `prompt_2.md` pastes text from a named reference. `REVIEW.md` says whether the two prompts ran in one session or two, and what that allows one to conclude. The three constraints (`requires`, a concept, `static_assert`) must still accept a valid type.

**HW4.** `starter/` never changes; `before/` is the corrected copy; `after_9b/` is never edited by hand. Provenance goes in `PROVENANCE.md`, not in the file. The refactored file has no `for`, `while` or `do`; loops the model left are reported, not converted. The benchmark output has a fixed six-column format and ends with a `# total` line; `make_table.py` uses the standard library only.

**HW5.** Run `make check-legacy` before the A2 commit. `prompt_tests.md` must not list the required tests. `MUTANT_TEST_OBJS` must be set, and the test program must end with `return report();`. The `float` runs use the same templates as the `double` runs. Predictions for B2 and B3 are committed before `stability` and `bench` run. The new program's output matches `old_fixed.txt` to 10 significant digits.

**HW6.** `make warnings` output is committed before the first fix. The dual derivative in `tests/test_dual.cpp` comes from `problem->g(Dual<double>::variable(x)).deriv()`, not through `DualDerivative`, or the mutants are never seen. Catch clauses run from the most derived class to the base. A stream's precision changes only inside a block that holds a `StreamState`. The method order in `cases.cpp` is fixed. A model that is not named counts as not through OpenCode.

## Models and machines

The pages name the model for each task (`ornith:9b`; `ornith:35b` where allowed). Copy the tag from the `/models` list and mind the capitalization. On the department servers (`pamd` gateway, then a compute machine), export the session and push before changing machines.
