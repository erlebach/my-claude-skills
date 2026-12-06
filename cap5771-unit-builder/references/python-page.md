# Python page and its demonstrations

Each unit can have a Python page, where students run the unit's computations and experiment with them. The pilot is Module 2 unit 1 (2026-12-06). Its source is `build/module-02/unit1_python.qmd`, and its build is `build/module-02/build_python_unit1.py`. The build script's docstring lists every transformation.

## Where demonstrations go (author, 2026-12-06)

- **The course notes have no interactive demonstrations.** Students experiment on the unit's Python page, which holds a series of demonstrations.
- **The interactives stay separate and self-contained** (`references/interactive.md`).
- **The notebook in the zip has no demonstrations.** It holds only the code and its outputs.

## The five design rules (locked by the author, 2026-12-06)

- **D1, coverage.** Put a demonstration wherever it is useful. Add a control only where changing it teaches something or builds intuition. There is no quota per section.
- **D2, controls.** The control fits the task, by the course rule in `references/explainer.md`, "Choose the control for the task":
    - a slider for about 5 or more ordered settings;
    - segmented buttons for 2 to 4 named settings;
    - a drop-down menu, or a click, to choose one object;
    - a checkbox for on or off.

  The figure also fits the task: a curve, a table, a scatter plot or bars.
- **D3, placement and form.**
    - **Placement:** right after the code that the demonstration changes.
    - **Box:** a teal border and a light fill (`#0f766e`), a "Try it" label, and the demonstration's question as its title.
    - **Visible description:** what the figure shows, what to change, and what to notice. Write it as the text of the widget div, `::: {.widget name="..."}`, in the `.qmd` file. The build puts it inside the box, in `{{< pywidget >}}…{{< /pywidget >}}`. The build stops if the description is empty.
    - **Accessibility:**
        - every control has a label and shows its value;
        - the SVG has `role="img"` and a label that changes with the values;
        - the output has `aria-live="polite"`;
        - every control works with the keyboard.
- **D4, the rail.** The "In Python" block of a rail panel only links to the section's demonstrations. Each link reads "Try it on the Python page: <question>" and goes to the demonstration's anchor. The rail does not show the demonstration.
    - Name the panel in the widget div: `::: {.widget name="extra-items" panel="section-09-binary-vectors"}`.
    - The build writes the links to `python-panels.json` (`widgets`), and `rail.html` shows them.
    - The build stops if `panel` is missing or is not a section file.
- **D5, the pilots.** The two pilot widgets of Module 2 unit 1 stay, brought up to D2 and D3.

## How a demonstration is computed

- **No arithmetic in the browser.** Python computes every value that the page shows, for every combination of control settings. `build/python/pywidget.py` writes them to `data/pywidgets/<unit>/<id>.json`. The script `assets/js/pywidget.js` only looks the values up.
- **Check each value against the notes.** For example, the notes give correlation 0 for y = x² over x = −3…3. The demonstration must show the same value.

## Before you propose a demonstration

- Do not add a demonstration that the course already has. For example, the Minkowski r slider is in the Module 2 explainer, and the nearest customer is in `nearest.html`.
- Propose the list to the author as a table: section, question, control, figure. Wait for the author's approval before you build (`~/.claude/memory/feedback/ask-before-implementing-design.md`).

## Files

| Part | File |
|---|---|
| Source of the page, the notebook and the widgets | `build/module-NN/unitK_python.qmd` |
| Build | `build/module-NN/build_python_unitK.py` (about 15 seconds) |
| Quarto filter for `::: {.gotcha}` and `::: {.widget}` | `build/python/gotcha.lua` |
| Widget helper | `build/python/pywidget.py` |
| Course Python | `envs/cap5771-py` (uv, Python 3.12), from `build/python/requirements.txt` |
| Site: widget | `layouts/_shortcodes/pywidget.html`, `assets/js/pywidget.js` |
| Site: rail "In Python" blocks and gotchas | `layouts/modules/rail.html`, from `python-panels.json` |

Change the `.qmd`, the build script or the templates. Never change the generated `python.md`, `python-panels.json`, `data/pywidgets/*.json` or the zip.

## Same build, same files

A Matplotlib SVG has random ids and the time of the run, so each build changes the file in the figures repository. Put this hidden cell at the top of each Python page's `.qmd` file:

```python
#| include: false
import os
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "cap5771"   # ids from a fixed salt
os.environ["SOURCE_DATE_EPOCH"] = "0"      # a fixed date in place of the time of the run
```

Do not use `%config InlineBackend.print_figure_kwargs = {...}` for the date: it replaces Quarto's own setting (`bbox_inches: tight`), and the figure comes out as a raw `<img>`. Check: build twice; `cmp` finds the SVG identical (Module 2 unit 1, 2026-12-06).

## Quarto quirks (the build script handles them)

- Quarto rejects unknown cell options. Use `#| tags: [...]`.
- Its notebook writer damages the outputs, so the build reruns the notebook with nbclient.
- `\(` loses its backslash. Write `$…$` in the source.
- A figure with `fig-alt` comes out as a raw `<img>`.
- Quarto prints an `error()` of a Lua filter as `ERROR (gotcha.lua:46) …` and exits with code 0. The build script stops when Quarto's error output contains `ERROR`. Without that check, no filter check stops the build (found 2026-12-06).

## Checks

- Build the site. The build must show no error and no warning.
- Open the page in a browser at 1600 and 390 px, in light and dark mode. Move every control through every setting.
- Operate every control with the keyboard only.
- Run axe on the widgets: 0 violations.
