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

## Scatter plot with groups (2026-12-07)

A clustering demonstration shows each point's cluster. Give `scatter` an expression for the labels:

```python
figure=scatter("(Z[:, 0], Z[:, 1])", xlabel="visits (z-score)", ylabel="basket (z-score)",
               groups="km.labels_ + 1", key="cluster {}",
               centers="(km.cluster_centers_[:, 0], km.cluster_centers_[:, 1])", center_name="centroid")
```

- **`groups`:** one label per point. Each label gets a color and a marker shape, the same in every case, so color is never the only cue (WCAG 1.4.1). Labels that are all numbers are sorted as numbers. Other labels keep the order in which they first appear.
- **`key`:** the text of each label in the key under the plot, as `key.format(label)`. The key lists only the groups of the case shown.
- **`noise`:** the label of points that belong to no cluster, for example `noise=-1` for DBSCAN. These points are hollow gray circles, and the key calls them "noise".
- **`centers`:** an expression that gives `(xs, ys)`, drawn as crosses and named `center_name` in the key. A case with no centers (empty lists) has no crosses and no key entry.
- **At most 8 groups** over all the cases, without noise. `widget()` stops with an error for more. Number the labels the same way in every case, for example `labels_ + 1` for K-means, and DBSCAN's labels + 1 with noise kept at −1.
- **Same labels, same color:** K-means numbers its clusters at random. If the cluster of a segment must keep its color as the control changes, relabel the clusters in the code, for example by the smallest point index in each cluster.
- **Colors:** each of the 8 colors has a contrast of at least 3:1 with the widget background, in light and dark mode (WCAG 1.4.11).
- **Check:** `check_pywidgets.py` compares the group of every marker, the number of crosses and the text of the key with the JSON.
- A scatter without `groups` and `centers` gives the same JSON as before, so the earlier pages did not change.

## Links to the interactives (author, 2026-12-07)

A Python page links to each step of the unit's interactives that shows the idea of the code. It does not repeat the interactive. Put an empty div right after the code cell for that idea:

```markdown
::: {.interactive name="kmeans_steps" step="kpp"}
:::
```

- **`name`:** the interactive's file name, without `.html`.
- **`step`:** optional. A key of the interactive's `STEPS` table. The build finds the dataset `ds` from the step; give `ds` only to choose between two datasets that have the same step key.
- **Other attributes:** options of the interactive's URL hash, for example `f="C3"` or `m="ward"`. Each must be an option of the interactive, with one of its values.
- **Rendered line:** "See it step by step: *Where do the centroids go?*, step “K-means++” (First centroid: C3) ↗ (opens in a new tab)". Without a step: "See it in the interactive: …". The title comes from `data/interactives.yaml`. The step label, and the label and value of each option that the link sets, come from the interactive's `STEPS` table, so two links to one step read differently: "step “Merge” (Cluster proximity: Single link)" and "(Cluster proximity: Complete link)". The link opens a new tab.
- **Build:** `gotcha.lua` writes a mark, and `pybuild.interactive_link()` turns it into `{{< pyinteractive >}}`. The build stops if the interactive is not in `data/interactives.yaml`, is planned, has no file, or has no such step, option or value.
- **Notebook:** the zip's notebook gets no link line, as it has no demonstrations.
- **Check:** `build/python/check_interactive_links.py [check-build folder] [--break]` checks every line of the check build against the interactives and the `.qmd` files.
- **Placement:** use the step's `notes:` anchor in the interactive to find the notes heading, and the Python section that covers that heading. One line for each step; a second line for the same step only for another option that shows another case (for example the poor start of `km`).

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
