# Python page and its demonstrations

Each unit can have a Python page, where students run the unit's computations and experiment with them. The pilot is Module 2 unit 1 (2026-12-06); Module 2 unit 2 is the second. The source of unit K is `build/module-NN/unitK_python.qmd`. Its script, `build/module-NN/build_python_unitK.py`, only configures the unit: front matter, the zip's README and the CSV files. The build itself is shared: `build/python/pybuild.py`, whose docstring lists every output and transformation.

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

## Page layout (author, 2026-12-06)

- **No right sidebar.** `pybuild.configure()` adds `layout: python`, `sidebar: false` and `bodyclass: python-page` to the front matter of every Python page. Code, output, tables, widgets and gotcha boxes use the full main column (up to 1,111 px). Paragraphs, lists and headings keep `max-width: 72ch` (`assets/css/custom.css`, `.python-page`). At 1440 px, the code and output blocks of Module 2 unit 2 that scroll sideways fell from 24 to 1.
- **"← Return to the course: <unit>"** above the title links to the unit's rail page (`layouts/modules/python.html`).
- **The rail opens the Python page in a new tab:** `target="_blank" rel="noopener"`, ↗, and the words "(opens in a new tab)", as for the interactives. The links to the course notes stay in the same tab.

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
| Build of one unit: configuration | `build/module-NN/build_python_unitK.py`: `FRONT`, `README`, `CSVS`, `write_csvs()`, then `pybuild.configure(...)` and `pybuild.main()` (about 15 seconds) |
| Build: shared code | `build/python/pybuild.py` |
| Browser check of the widgets | `build/python/check_pywidgets.py module-NN/<unit> [--port 1321] [--break]` |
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

## A new unit's Python page

1. Copy the configuration script of a unit, and change `UNIT`, `FRONT`, `README`, `CSVS` and `write_csvs()`. Write the CSV files from the unit's data script (the numbers script), so that they hold the data of the notes and the Data page.
2. Write `unitK_python.qmd`: the hidden first cell ("Same build, same files"), one `##` section per notes section that has computations, the code tagged `panel:section-…` (and `tab:…`), a hidden `assert` cell after each section for every number of the notes that it shows.
3. Find the gotchas by running the libraries, not from memory. Compare each library function with the notes' formula on the notes' data (Module 2 unit 2 found 10: `pd.cut` edges, `pd.qcut` quantiles, `scipy.stats.entropy` in nats, `median_abs_deviation`, `RobustScaler`, `StandardScaler`, calendar weeks of `resample("W")`, `OneHotEncoder` categories, the arbitrary sign of a PCA component, `round(2)` of 7.525, the FFT's frequency 0).
4. Add `python:` and `notebook:` to `materials` in `unit.yaml`.
5. Build three times; `shasum` of every output must be the same.

## Lessons from Module 2 unit 2 and Module 3 (2026-12-06)

- **The notebook has no hidden cells.** A cell that uses a name imported only in a hidden cell (`plt` from the SVG cell) runs on the page and fails in the notebook. The build runs the notebook and stops; import what each cell needs in a visible cell.
- **NumPy scalars:** `repr(np.float64(7.5))` is `np.float64(7.5)`. Convert with `float()` before `Decimal(repr(...))`.
- **Curve ticks:** a numeric slider gets its values as x positions. For settings that are not evenly spaced (1, 2, 10, 24, 100, 168), give `x=range(len(values))` and `curve(..., xticks="settings")`, which labels each setting. Use `xticks="settings"` also for a few integers (n = 2 … 8), where even ticks fall at 3.5 and 6.5. Look at a screenshot of each curve.
- **A scatter's axes are shared by all its cases.** Put every case on one scale (z-scores in both settings, not °C in one and z-scores in the other), or the points of one case fill a corner. A scatter of more than 100 points gets smaller dots.
- **The widget's code is the code that ran.** Do not cache results in a hidden cell and look them up in the shown code: a student who copies the code then gets a name error. `widget()` runs the code once for each case anyway, so a cache saves no time (Module 3 unit 2, 2026-12-06).
- **When a library cannot give the notes' numbers** (scikit-learn breaks ties between equal splits at random, and no `random_state` gave the notes' trees), write a short visible function that follows the notes, use it for the notes' numbers, and show the library in a gotcha (Module 3 unit 2: `grow`).
- **Printed output in pieces:** the kernel can split one `print` into two stream outputs, so two builds gave different zips. `pybuild.execute()` joins them and stores every stream as a list of lines. Check reproducibility with at least three builds, not two.
- **Descriptions quote the widget's values.** Read every case's output before you write "falls slowly up to a month": the run said up to 91 days.

## Checks

- Build the site. The build must show no error and no warning.
- `build/python/check_pywidgets.py module-NN/<unit>` with a preview on port 1321 (`hugo server -p 1321 --disableLiveReload`). It sets every case of every widget, at 1600 and 390 px, in light and dark mode, and compares the output and the figure with the JSON. It also checks for sideways scroll, runs axe on each widget (0 violations), Tabs through every control, and moves a slider with the arrow keys. Run it once with `--break`: it must fail.
- Look at a screenshot of every figure.
- Run `check_prose.py` on the `.qmd` file. Write no dollar sign in its prose: `$…$` is math. Write "50,000 dollars".
